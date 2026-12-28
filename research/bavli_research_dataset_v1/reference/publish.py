"""Rebuild source-free public reference views from sealed private readings."""
from collections import Counter
import re
import sys
from pathlib import Path
from compare import locked, load, require, run, sha, json, hashlib

HERE=Path(__file__).resolve().parent
VERSION="source_first_52_v1"
LOCKS={"A":"6169ca2deb690db718fc9877afdef268eb32b6276558a5c583c9ba126bcf92f1",
       "B":"486c7257ee091082c9954a258dc438cd37e681df4d82b804632cb4ab5549250c"}


def write(name, obj):
    data=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=1)+"\n").encode()
    (HERE/name).write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def publish(root):
    result=run(root)
    require(result.get("locks")==LOCKS,"absent or changed reviews")
    d=root/"coordinator"
    require(json.loads(json.dumps(result))==load(d/"comparison.json"),"comparison drift")
    choices=load(HERE/"judgments.json")
    records=load(d/"production.json")["records"]
    sources=load(root/"A/source.json")
    cases={c["case_id"]:c for c in load(d/"map.json")}
    readings={k:locked(root/k)[1] for k in LOCKS}
    totals={}
    for side,answers in readings.items():
        totals[side]={field:sum(len(x[field]) for x in answers.values()) for field in ("statements","relations")}
        for case in answers.values():
            for item in case["statements"]+case["relations"]:
                quote=item.pop("quote")
                item["quote_sha256"]=hashlib.sha256(quote.encode()).hexdigest()
                item["plain_starts"]=[m.start() for m in re.finditer("(?="+re.escape(quote)+")",sources[item["ref"]])]
                item["length"]=len(quote)
    decisions=[]
    counts={g:Counter() for g in ("probability","risk","control")}
    for k,c in cases.items():
        counter=counts[c["group"]]
        counter["paired"]+=1
        if not c["record_ids"]:
            counter["no_direct_citation"]+=1
        a,b=[readings[s][k]["boundaries"] for s in LOCKS]
        boundary=choices["boundary_choices"].get(k[1:])
        require((re.findall(r"\d+[ab]:\d+",a)!=re.findall(r"\d+[ab]:\d+",b))==bool(boundary),k)
        other=choices["other_disagreements"].get(k[1:])
        if boundary or other:
            counter["adjudicated_cases"]+=1
            if boundary:
                counter["boundary"]+=1
            if other:
                counter["other"]+=1
            decisions.append(dict(case_id=k,ref=c["ref"],group=c["group"],boundary=boundary,other=other))
    proposals=[]
    for suffix,prefix,task,ref,change in choices["proposals"]:
        c=cases["W"+suffix]
        r,=[r for r in records if r["record_id"] in c["record_ids"] and r["record_id"].startswith("rec_"+prefix)]
        require(ref in sources and len(r["content_sha256"])==64,ref)
        counts[c["group"]]["proposals"]+=1
        counts[c["group"]][task]+=1
        proposals.append(dict(case_id=c["case_id"],group=c["group"],ref=c["ref"],evidence_ref=ref,
                              evidence_plain_sha256=hashlib.sha256(sources[ref].encode()).hexdigest(),
                              task=task,record_id=r["record_id"],revision_id=r["revision_id"],
                              expected_before_sha256=r["content_sha256"],proposal=change,
                              disposition="pending_producer_review",accepted=False,replayed=False))
    for suffix,change in choices["unit_additions"].items():
        c=cases["W"+suffix]
        require(not c["record_ids"],"unexpected citation")
        oid,=c["occurrence_ids"]
        o,=[o for o in load(d/"production.json")["occurrences"] if o["occurrence_id"]==oid]
        counts[c["group"]]["proposals"]+=1
        counts[c["group"]]["local_omission"]+=1
        proposals.append(dict(case_id=c["case_id"],group=c["group"],ref=c["ref"],
                              occurrence_id=oid, task="local_omission",proposal=change,
                              expected_before_sha256=hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=False,
                                  separators=(",",":")).encode()).hexdigest(),
                              hash_basis="frozen SQLite occurrence row as sorted compact UTF8 JSON",
                              evidence_plain_sha256=hashlib.sha256(sources[c["ref"]].encode()).hexdigest(),
                              disposition="pending_producer_review",accepted=False,replayed=False))
    hashes={name:write(name,obj) for name,obj in [
        ("readings.json",readings),("adjudication.json",decisions),("repairs.json",proposals)]}
    hashes["judgments.json"]=hashlib.sha256((HERE/"judgments.json").read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    meta=dict(version=VERSION,release="bavli_v1_eefbbe8b40e2",locks=LOCKS,
              sample=result["manifest_sha256"],comparison_sha256=sha(d/"comparison.json"),
              adjudication="AI only, focal propositions and window endpoints, no human validation",
              totals=totals,groups=counts,files=hashes,admitted=False,training_eligible=False)
    write("REFERENCE.json",meta)
    print(counts)


if __name__=="__main__":
    publish(Path(sys.argv[1]))
