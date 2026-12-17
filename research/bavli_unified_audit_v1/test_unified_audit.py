"""Unit tests for unified cross-branch validator, scholar disambiguation, leakage guard, and incremental cache."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_scholar_registry import classify_attribution, extract_item_attributions
from unified_validator import build_steinsaltz_shingle_index, check_steinsaltz_leakage


class TestScholarDisambiguation(unittest.TestCase):
    def test_rav_vs_patronymics_not_merged(self) -> None:
        rav = classify_attribution("רב")
        asi = classify_attribution("רב אסי")
        yehuda = classify_attribution("רב יהודה")
        huna = classify_attribution("רב הונא")
        self.assertEqual(rav["category"], "named_scholar")
        self.assertEqual(rav["canonical"], "רב")
        self.assertNotEqual(rav["canonical"], asi["canonical"])
        self.assertNotEqual(rav["canonical"], yehuda["canonical"])
        self.assertNotEqual(rav["canonical"], huna["canonical"])
        self.assertEqual(asi["canonical"], "רב אסי")
        self.assertEqual(yehuda["canonical"], "רב יהודה")

    def test_rabba_vs_rava_strictly_separate(self) -> None:
        rabba = classify_attribution("רבה")
        rava = classify_attribution("רבא")
        self.assertEqual(rabba["canonical"], "רבה")
        self.assertEqual(rava["canonical"], "רבא")
        self.assertNotEqual(rabba["canonical"], rava["canonical"])

    def test_yohanan_vs_hasandlar_separate(self) -> None:
        yoh = classify_attribution("רבי יוחנן")
        yoh_s = classify_attribution("ר' יוחנן הסנדלר")
        self.assertEqual(yoh["canonical"], "רבי יוחנן")
        self.assertEqual(yoh_s["canonical"], "רבי יוחנן הסנדלר")
        self.assertNotEqual(yoh["canonical"], yoh_s["canonical"])

    def test_resh_lakish_aliases_and_ambiguous_rl(self) -> None:
        a = classify_attribution("ריש לקיש")
        b = classify_attribution("רשב״ל")
        c = classify_attribution("רבי שמעון בן לקיש")
        d = classify_attribution("בר לקיש")
        amb = classify_attribution("ר״ל")
        self.assertEqual({a["canonical"], b["canonical"], c["canonical"], d["canonical"]}, {"רבי שמעון בן לקיש (ריש לקיש)"})
        self.assertEqual(amb["category"], "ambiguous_abbreviation")

    def test_stam_and_compound_separated(self) -> None:
        for s in ("סתם", "סתמא דגמרא", "מתני׳", "תנא קמא", "חד אמר", "anonymous"):
            res = classify_attribution(s)
            self.assertEqual(res["category"], "anonymous_stam", msg=s)
        comp = classify_attribution("אביי ורבא")
        self.assertEqual(comp["category"], "compound_or_multi")

    def test_schema_adapters_extract_roles(self) -> None:
        jsonl_item = {
            "kind": "claim",
            "raw": {"holder": "רב", "transmitter": "רב יהודה", "reporting_speaker": "גמרא"},
        }
        a1 = extract_item_attributions(jsonl_item, "jsonl_v1")
        self.assertEqual(a1["holders"], ["רב"])
        self.assertEqual(a1["transmitters"], ["רב יהודה"])

        c1_item = {
            "kind": "position",
            "raw": {"roles": [{"role": "holder", "surface": "ושוין", "resolution": "בית שמאי ובית הלל"}, {"role": "tanna", "surface": "מתני׳", "resolution": "anonymous"}]},
        }
        a2 = extract_item_attributions(c1_item, "c1_chunks")
        self.assertIn("בית שמאי ובית הלל", a2["holders"])
        self.assertTrue(a2["had_explicit_stam_role"])

        fv2_item = {
            "kind": "claim",
            "raw": {"roles": [{"role": "holder_or_speaker", "surface": "רבא"}, {"role": "transmitter", "surface": "רב אשי"}]},
        }
        a3 = extract_item_attributions(fv2_item, "codex_fv2")
        self.assertEqual(a3["holders"], ["רבא"])
        self.assertEqual(a3["transmitters"], ["רב אשי"])


class TestLeakageAndIncrementalCache(unittest.TestCase):
    def test_steinsaltz_leakage_detector(self) -> None:
        stz_prose = "כאן מפרש הרב עדין שטיינזלץ שההלכה נקבעה כשיטת רבי יוחנן משום שהסוגיה דחתה את הקושיה הראשונה"
        shingles, joined = build_steinsaltz_shingle_index([stz_prose], shingle_len=40, stride=5)
        # Positive: copied 65 chars of Steinsaltz prose
        self.assertIsNotNone(check_steinsaltz_leakage(stz_prose[:70], shingles, joined, shingle_len=40, min_match_len=60))
        # Negative: short paraphrase
        paraphrase = "רבי יוחנן קובע את ההלכה לאחר דחיית הקושיה הראשונה."
        self.assertIsNone(check_steinsaltz_leakage(paraphrase, shingles, joined, shingle_len=40, min_match_len=60))

    def test_incremental_cache_fingerprint_changes_on_edit(self) -> None:
        from unified_validator import batch_fingerprint

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "batch.json"
            p.write_text('{"a": 1}', encoding="utf-8")
            batch = {"files": [p]}
            fp1 = batch_fingerprint(batch, "abc")
            fp2 = batch_fingerprint(batch, "abc")
            self.assertEqual(fp1, fp2)
            p.write_text('{"a": 12345}', encoding="utf-8")
            fp3 = batch_fingerprint(batch, "abc")
            self.assertNotEqual(fp1, fp3)


class TestParallelSugyaClustering(unittest.TestCase):
    def test_tokenize_and_shingles_strip_markup_and_quotes(self) -> None:
        from build_parallel_clusters import make_shingles, tokenize_hebrew

        toks = tokenize_hebrew('<b>א"ר יהודה</b> אמר רב: כל השומר פקדון')
        self.assertEqual(toks, ["אר", "יהודה", "אמר", "רב", "כל", "השומר", "פקדון"])
        sh = make_shingles(toks, k=5)
        self.assertEqual(len(sh), 3)
        self.assertEqual(sh[0], "אר יהודה אמר רב כל")

    def test_union_find_and_df_filtering(self) -> None:
        from build_parallel_clusters import UnionFind

        uf = UnionFind(4)
        uf.union(0, 2)
        uf.union(2, 3)
        self.assertEqual(uf.find(0), uf.find(3))
        self.assertNotEqual(uf.find(0), uf.find(1))


if __name__ == "__main__":
    unittest.main()
