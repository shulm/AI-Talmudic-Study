"""Complete textual-parallel exports: every edge, every assignment, every singleton.

Three products are kept apart:
  * text_reuse      - occurrences that share enough rare source wording (candidates, none reviewed)
  * thematic        - neighbours in producer titles/summaries/claims (weak, language-dependent)
  * leakage         - deliberately over-inclusive groups that must never straddle a split
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from . import ids
from .source import plain

K = 5
MAX_DF = 6                                   # a rare shingle occurs in at most this many source segments
RETAIN = dict(shared=3, words=7)             # every pair at or above this is exported
FAMILY = dict(shared=8, words=20)            # thresholds of the 2026-12-17 audit engine
# Leakage uses about twelve consecutive rare words. At the RETAIN level formulaic wording chains 60% of all
# units into one group; pairs below LEAK are exported and counted per unit instead (weak_links_across_split).
LEAK = dict(shared=8, words=12)
TRAIN_ONLY_SIZE = 500                        # a group this large cannot serve as held-out data
NEAR = 5                                     # source distance below which reuse is local repetition
WORD = re.compile(r"[א-ת]+")
SPLIT_SEED = "bavli_v1|20261227"
RATIOS = (("train", .70), ("dev", .85), ("test", 1.0))


def tokens(raw):
    t = plain(raw)
    for c in "\"'״׳":
        t = t.replace(c, "")
    return WORD.findall(t)


class UF:
    def __init__(self, items):
        self.p = {i: i for i in items}

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            lo, hi = (a, b) if a < b else (b, a)
            self.p[hi] = lo

    def groups(self):
        g = defaultdict(list)
        for i in self.p:
            g[self.find(i)].append(i)
        return [sorted(v) for _, v in sorted(g.items())]


def split_of(group_key):
    """Depends only on the group's anchor, so adding unrelated data never moves a group."""
    x = int(ids.sha256_bytes(f"{SPLIT_SEED}|{group_key}".encode())[:12], 16) / 16 ** 12
    return next(n for n, c in RATIOS if x < c)


def segment_edges(source):
    """Rare-shingle matches between source segments across the whole Bavli, annotated or not."""
    post = defaultdict(list)
    for t in sorted(source.by_tractate):
        for sid in source.by_tractate[t]:
            w = tokens(source.segments[sid].raw or "")
            for sh in {tuple(w[i:i + K]) for i in range(len(w) - K + 1)}:
                post[sh].append(sid)
    pairs = defaultdict(list)
    for sh, ss in post.items():
        if 2 <= len(ss) <= MAX_DF:
            ss = sorted(ss)
            for i, a in enumerate(ss):
                for b in ss[i + 1:]:
                    pairs[(a, b)].append(sh)
    return pairs


def assign_split(key, members, frozen):
    old = {frozen[o] for o in members if frozen and o in frozen}
    if len(old) > 1:
        return "conflict_excluded"
    if len(members) >= TRAIN_ONLY_SIZE:
        return "train" if not old or old == {"train"} else "oversized_excluded"
    return next(iter(old)) if old else split_of(key)


def build(b, frozen=None):
    src = b.source
    occ = b.occ
    core = defaultdict(list)
    at = defaultdict(list)
    for s in b.t["occurrence_spans"]:
        if s["span_role"] == "core":
            core[s["occurrence_id"]].append(s["segment_id"])
            at[s["segment_id"]].append(s["occurrence_id"])
    segs = src.segments
    pos = {o: (occ[o]["tractate"], segs[v[0]].order, segs[v[-1]].order) for o, v in core.items()}
    pairs = segment_edges(src) if src.has_text else {}

    shared = defaultdict(set)
    links = defaultdict(list)
    for (x, y), shs in sorted(pairs.items()):
        words = len({w for sh in shs for w in sh})
        if len(shs) >= RETAIN["shared"] and words >= RETAIN["words"]:
            sx, sy = segs[x], segs[y]
            near = sx.tractate == sy.tractate and abs(sx.order - sy.order) <= NEAR
            b.add("segment_parallel_edges", edge_id=ids.derived_id("spe_", x, y), src_segment_id=x, tgt_segment_id=y, shared_rare_shingles=len(shs), unique_anchor_words=words, local_repetition=near,
                  sample_anchors=[" ".join(s) for s in sorted(shs)[:3]], review_state="unreviewed_candidate")
        for u in at.get(x, ()):
            for v in at.get(y, ()):
                if u != v:
                    k = (u, v) if u < v else (v, u)
                    shared[k].update(shs)
                    if len(links[k]) < 6:
                        links[k].append([x, y] if u < v else [y, x])
    # Overlapping source ranges are one problem however many producers annotated it.
    same = defaultdict(int)
    for s, os_ in at.items():
        os_ = sorted(os_)
        for i, u in enumerate(os_):
            for v in os_[i + 1:]:
                same[(u, v)] += 1
    fam, leak = UF(sorted(occ)), UF(sorted(occ))
    stats, weak = Counter(), []
    for (u, v), n in sorted(same.items()):
        leak.union(u, v)
        b.add("parallel_edges", edge_id=ids.derived_id("ped_", u, v, "same_source"), src_occurrence_id=u, tgt_occurrence_id=v, edge_type="same_source_overlap", shared_rare_shingles=None, unique_anchor_words=None,
              shared_segments=n, evidence_segments=[], sample_anchors=[], used_in=["leakage"], review_state="deterministic")
        stats["same_source_overlap"] += 1
    for (u, v), shs in sorted(shared.items()):
        words = {w for sh in shs for w in sh}
        if len(shs) < RETAIN["shared"] or len(words) < RETAIN["words"]:
            continue
        a, c = pos[u], pos[v]
        overlap = (u, v) in same
        near = a[0] == c[0] and max(a[1], c[1]) - min(a[2], c[2]) <= NEAR
        strong = len(shs) >= FAMILY["shared"] and len(words) >= FAMILY["words"]
        used = []
        typ = "same_source_text" if overlap else "local_repetition" if near else "text_reuse_family_candidate" if strong else "text_reuse_weak_candidate"
        if not overlap:
            if len(shs) >= LEAK["shared"] and len(words) >= LEAK["words"]:
                leak.union(u, v)
                used.append("leakage")
            else:
                weak.append((u, v))
            if strong and not near:
                fam.union(u, v)
                used.append("text_reuse")
        stats[typ] += 1
        b.add("parallel_edges", edge_id=ids.derived_id("ped_", u, v, "text"), src_occurrence_id=u, tgt_occurrence_id=v, edge_type=typ, shared_rare_shingles=len(shs), unique_anchor_words=len(words), shared_segments=same.get((u, v), 0),
              evidence_segments=links[(u, v)], sample_anchors=[" ".join(s) for s in sorted(shs)[:3]], used_in=used, review_state="unreviewed_candidate")
    # Recorded continuations and adjacent open boundaries belong to one discussion.
    for r in b.t["occurrence_relations"]:
        u, v = r["src_occurrence_id"], r["tgt_occurrence_id"]
        if u is None:
            u = next(iter(at.get(r["src_segment_id"], [])), None)
        if v is None:
            v = next(iter(at.get(r["tgt_segment_id"], [])), None)
        if u and v and u != v:
            leak.union(u, v)
            stats["recorded_continuation"] += 1
    order = defaultdict(list)
    for o, (t, lo, hi) in pos.items():
        order[(occ[o]["namespace"], t)].append((lo, hi, o))
    for ns, row in order.items():
        row.sort()
        for (l1, h1, u), (l2, h2, v) in zip(row, row[1:]):
            if l2 == h1 + 1 and occ[u]["boundary_right"] == "open" and occ[v]["boundary_left"] == "open":
                b.add("occurrence_relations", occurrence_relation_id=ids.derived_id("orl_", u, v, "adjacent_open"), src_occurrence_id=u, tgt_occurrence_id=v, src_segment_id=core[u][-1], tgt_segment_id=core[v][0], type="continuation",
                      basis="both_producer_boundaries_open_and_adjacent", review_state="unreviewed", artifact_id=None, note=None)
                leak.union(u, v)
                stats["adjacent_open_boundary"] += 1

    rows = []
    themes, tedges = thematic(b)
    for (u, v), sim in tedges:
        b.add("thematic_edges", edge_id=ids.derived_id("ted_", u, v), src_occurrence_id=u, tgt_occurrence_id=v, cosine=sim, review_state="unreviewed_candidate")
    group_of, split_by = defaultdict(dict), {}
    for kind, uf in (("text_reuse", fam), ("leakage", leak), ("thematic", themes)):
        for m in uf.groups():
            anchor = min(m, key=lambda o: pos[o] if o in pos else ("", 0, 0))
            key = f"{core[anchor][0]}|{anchor}" if core.get(anchor) else anchor
            gid = ids.derived_id("grp_", kind, key)
            split = None
            if kind == "leakage":
                split = assign_split(key, m, frozen)
            b.add("groups", group_id=gid, group_type=kind, size=len(m), singleton=len(m) == 1, tractates=sorted({occ[o]["tractate"] for o in m}), split=split,
                  review_state="unreviewed_candidate" if kind != "leakage" else "conservative_not_a_parallel_claim")
            for o in m:
                split_by.setdefault(o, None)
                if kind == "leakage":
                    split_by[o] = split
                rows.append((gid, kind, o, split))
                group_of[kind][o] = gid
    crossing = Counter(o for u, v in weak if split_by[u] != split_by[v] for o in (u, v))
    for gid, kind, o, split in rows:
        b.add("group_memberships", group_id=gid, group_type=kind, occurrence_id=o, split=split, weak_links_across_split=crossing[o] if kind == "leakage" else None)
    stats["weak_pairs_across_splits"] = sum(split_by[u] != split_by[v] for u, v in weak)
    b.group_of = group_of
    b.parallel_stats = dict(stats)
    return stats


def thematic(b, k=5, floor=.45):
    """Mutual nearest neighbours over producer wording; reported as similarity, never as a parallel."""
    from scipy.sparse import csr_matrix
    texts = defaultdict(list)
    for o in b.t["occurrences"]:
        texts[o["occurrence_id"]] += [o["title"] or "", o["title"] or "", o["summary"] or ""]
    member = defaultdict(list)
    for m in b.t["occurrence_memberships"]:
        member[m["record_id"]].append(m["occurrence_id"])
    for r in b.rec.values():
        if r["version_status"] == "effective" and r["kind"] in ("question", "objection", "claim") and r["text"]:
            for o in member.get(r["record_id"]) or ([r["occurrence_id"]] if r["occurrence_id"] else []):
                texts[o].append(r["text"])
    oids = sorted(texts)
    bags = [Counter(re.findall(r"[א-ת]{2,}|[a-z]{3,}", " ".join(texts[o]).lower())) for o in oids]
    df = Counter(w for g in bags for w in g)
    vocab = {w: i for i, w in enumerate(sorted(w for w, n in df.items() if 2 <= n <= len(oids) * .08))}
    ri, ci, va = [], [], []
    for i, g in enumerate(bags):
        row = [(vocab[w], (1 + math.log(n)) * math.log(len(oids) / df[w])) for w, n in sorted(g.items()) if w in vocab]
        z = math.sqrt(sum(x * x for _, x in row)) or 1
        for j, x in row:
            ri.append(i), ci.append(j), va.append(x / z)
    X = csr_matrix((va, (ri, ci)), shape=(len(oids), len(vocab)))
    b.lexical = (oids, vocab, X)
    near = {}
    for a in range(0, len(oids), 512):
        S = (X[a:a + 512] @ X.T).tocsr()
        for i in range(S.shape[0]):
            lo, hi = S.indptr[i], S.indptr[i + 1]
            cand = [(round(float(v), 6), oids[j]) for v, j in zip(S.data[lo:hi], S.indices[lo:hi]) if v >= floor and j != a + i]
            near[oids[a + i]] = dict((o, v) for v, o in sorted(cand, key=lambda q: (-q[0], q[1]))[:k])
    uf, edges = UF(oids), []
    for u in oids:
        for v, sim in sorted(near[u].items()):
            if u < v and u in near[v]:
                edges.append(((u, v), sim))
                uf.union(u, v)
    return uf, edges
