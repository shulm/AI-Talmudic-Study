"""Validate two sealed reviews before opening the private coordinator data."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from collections import defaultdict, Counter


def load(p):
    return json.loads(p.read_bytes())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def locked(folder):
    path = folder / "answers.json"
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    require(digest == (folder/"answers.sha256").read_text("utf-8-sig").strip().split()[0].lower(), "lock mismatch")
    rows = json.loads(content)
    cases = load(folder/"cases.json")
    source = load(folder/"source.json")
    schema = load(folder/"blank.json")[0]
    require(len(rows) == len(cases) == 60 and sorted(r["case_id"] for r in rows) ==
            sorted(c["case_id"] for c in cases), "case set")
    for row in rows:
        cid = row["case_id"]
        require(set(row)==set(schema) and row["problem"] and row["boundaries"], cid)
        require(not row["commentary"], "base-only protocol")
        focus = next(c["ref"] for c in cases if c["case_id"]==cid)
        require(any(s["ref"]==focus for s in row["statements"]) or source[focus].startswith("הדרן עלך"), cid)
        ids = {s["id"] for s in row["statements"]}
        require(len(ids)==len(row["statements"]) and "" not in ids, cid)
        for key in ("statements", "relations"):
            for item in row[key]:
                require(set(item)==set(schema[key][0]), (cid,key))
                require(item["quote"].strip() and item["quote"] in source[item["ref"]], (cid,item))
                if key=="relations":
                    require(item["src"] in ids and item["tgt"] in ids and item["type"], cid)
                else:
                    require(item["text"] and isinstance(item["chain"],list), cid)
    return digest, {r["case_id"]:r for r in rows}


def norm(s):
    return re.sub("[^א-תa-z0-9]", "", (s or "").lower())


def overlap(x,y):
    a,b=norm(x),norm(y)
    return bool(a and b and (a in b or b in a))


def compare(case, reading, prod):
    """Generate review candidates. A common anchor alone cannot prove agreement."""
    ids=set(case["record_ids"])
    records={r["record_id"]:r for r in prod["records"] if r["record_id"] in ids}
    require(ids==records.keys(), "record mapping")
    matches=defaultdict(set)
    flags=[]
    def flag(task, statement, record=None):
        flags.append(dict(task=task,statement=statement,record_id=record,
                          expected_before_sha256=records[record]["content_sha256"] if record else None))
    def values(table,rid):
        return [x for x in prod[table] if x["record_id"]==rid]
    for s in reading["statements"]:
        if s["ref"]!=case["ref"]:
            continue
        sid=s["id"]
        for rid,r in records.items():
            if not any(e["segment_id"]==case["segment_id"] and overlap(s["quote"],e["quote"])
                       for e in values("record_evidence",rid)):
                continue
            matches[sid].add(rid)
            attrs=values("attributions",rid)
            if any(s[k] and not any(a["role"]==k and norm(a["surface"])==norm(s[k]) for a in attrs)
                   for k in ("holder","reporter","questioner","transmitter")):
                flag("role",sid,rid)
            if s["chain"] and not any([norm(v["surface"]) for v in json.loads(t["members"])]==
                                      list(map(norm,s["chain"])) for t in values("transmissions",rid)):
                flag("chain",sid,rid)
            qualifiers=" ".join(c["text"] or "" for c in values("conditions",rid))+" "+str(r["scope"] or "")
            if any(s[k] and not overlap(s[k],qualifiers) for k in ("scope","conditions","exceptions")):
                flag("condition_scope",sid,rid)
            if s["status"] and norm(s["status"])!=norm(r["argument_status"]):
                flag("argument_status",sid,rid)
        if not matches[sid]:
            flag("possible_omission",sid)
    for rid in sorted(ids-set().union(*matches.values())):
        flag("possible_unsupported_addition",None,rid)
    edges=defaultdict(set)
    for r in prod["relations"]:
        edges[r["src_record_id"],r["tgt_record_id"]].add(r["type"])
    for edge in reading["relations"]:
        a,b=edge["src"],edge["tgt"]
        pairs={(x,y) for x in matches[a] for y in matches[b] if x!=y}
        if pairs.intersection(edges):
            if not any(edge["type"] in edges.get(pair,()) for pair in pairs):
                flag("relation_type",[a,b])
        else:
            flag("check_direction" if any((y,x) in edges for x,y in pairs) else "unmatched_relation",[a,b])
    boundaries=[(o["first_ref"],o["last_ref"],o["boundary_left"],o["boundary_right"])
                for o in prod["occurrences"] if o["occurrence_id"] in case["occurrence_ids"]]
    if not boundaries or any(l!="closed" or r!="closed" or x not in reading["boundaries"] or y not in reading["boundaries"]
                             for x,y,l,r in boundaries):
        flag("boundary",None)
    return dict(alignment={k:sorted(v) for k,v in matches.items()},flags=flags,boundaries=boundaries)


def run(root):
    dest=root/"coordinator"
    missing=[k for k in "AB" if not all((root/k/f).is_file() for f in ("answers.json","answers.sha256"))]
    if missing:
        return dict(status="pending",missing=missing)
    reviews={k:locked(root/k) for k in "AB"}
    manifest=load(dest/"sample_manifest.json")
    require(manifest==load(Path(__file__).with_name("sample_manifest.json")), "wrong sample manifest")
    for path,digest in manifest["artifacts"].items():
        require(sha(root/path)==digest,path)
    prod=load(dest/"production.json")
    report=[]
    counts=defaultdict(Counter)
    for case in load(dest/"map.json"):
        cid=case["case_id"]
        output={k:compare(case,r[cid],prod) for k,(_,r) in reviews.items()}
        for k,result in output.items():
            counts[case["group"]][k+"_cases"]+=1
            counts[case["group"]].update(k+"_"+f["task"] for f in result["flags"])
        report.append(dict(case_id=cid,group=case["group"],readings=output))
    return dict(status="candidate_flags_only",locks={k:v[0] for k,v in reviews.items()},
                manifest_sha256=sha(dest/"sample_manifest.json"),counts=counts,cases=report)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("private_root", type=Path)
    root=ap.parse_args().private_root
    result=run(root)
    print(result["status"])
    if "cases" in result:
        with (root/"coordinator/comparison.json").open("xb") as f:
            f.write(json.dumps(result,sort_keys=True,ensure_ascii=False).encode())
