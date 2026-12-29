"""Run with python -B renderer_test.py. Requires only private J1 views and pinned aliases."""
import json
import re
from pathlib import Path
from renderer import Span, digest, render, query_adapter, polar_menu

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/"research/decision_functions_2026-12-29"
OLD=RUN/"bavli_decision_geometry_pilot_v1/runs/local01"
OUT=RUN/"bavli_source_incidence_feasibility_v1/runs/k01"
read=lambda path:json.loads(path.read_bytes())
if not __debug__:
    raise RuntimeError("enable assertions")
rejected=[]
def reject(case, fn):
    try:
        fn()
    except ValueError:
        rejected.append(case)
    else:
        raise AssertionError(case)

def check(text, edits=(), *, protect=(), kind="formulation", sha=None, approved_kind=None,
          role="scholarly_attribution"):
    h=sha or digest(text)
    approvals=[Span(approved_kind or kind,h,a,b,exact,"K4_fixture",role) for a,b,exact in edits]
    result,audit=render(text,kind,h,approvals,protected=protect,reviewed=True)
    mapping=audit["source_to_output"]
    assert len(mapping)==len(text)
    assert {i for i,x in enumerate(mapping) if x is None}=={i for a,b,_ in edits for i in range(a,b)}
    assert all(text[i]==result[x] for i,x in enumerate(mapping) if x is not None)
    return result,audit

a="לְשְׁמוּאֵל, אם השומר לא שמר חייב."
edit=[(2,a.index(","),a[2:a.index(",")])]
assert check(a,edit)[0]=="לְ[חכם], אם השומר לא שמר חייב."
for word in ("לא ","אם "):
    assert check(a,edit)[0]!=check(a.replace(word,""),edit)[0]
for word in ("לא","לאו","אם","חייב","פטור","השומר","אחד","רק","כל"):
    reject("substance_"+word,lambda:check(word,[(0,len(word),word)]))
name=[(0,5,"שמואל")]
reject("actor",lambda:check("שמואל קנה",name,role="buyer"))
reject("unresolved_role",lambda:check("שמואל קנה",name,protect=[(0,9)]))
reject("stale",lambda:check(" שמואל",name))
reject("digest",lambda:check("שמואל",name,sha="0"*64))
reject("kind",lambda:check("שמואל",name,approved_kind="source"))
reject("overlap",lambda:check("שמואל",name+name))
reject("short_alias",lambda:check("רב יהודה",[(0,2,"רב")]))
reject("residue",lambda:check("לשמואל"))
for t in ("per_031","תשובה נכונה","Shabbat 31a:1","דף י","✓"):
    reject("metadata_"+t,lambda:check(t))
q=[("s","q")]
h={("s",str(i)):i%2 for i in range(4)}
adapter=lambda qs,s:query_adapter(qs,s,authorized_queries=q,authorized_support=dict.fromkeys(h,2))
assert adapter(q,h)==(tuple(q),h)
for reason,qs,s in [("mapping",{q[0]:1},h),("field",[("s","q",1)],h),("duplicate",q*2,h),
                    ("badkey",[("s","")],h),("substitute",[("s","q2")],h),
                    ("extra",q,{**h,("s","unused"):1}),("missing",q,{}),
                    ("label",q,{**h,("s","1"):True}),("range",q,{**h,("s","0"):2})]:
    reject(reason,lambda:adapter(qs,s))
props=("החפץ בתוך החצר","החפץ מחוץ לחצר")
assert polar_menu(*props,question_affirms=True)==polar_menu(*props,question_affirms=False)[::-1]
reject("bare",lambda:polar_menu("כן","לא",question_affirms=True))

# No new query sample, model or ranking. Reconstruct existing alias matches.
views=read(Path.home()/"g55private/views.json")
index=read(OLD/"index.json")
displayed={i for m in read(OLD/"retrieval.json").values() for row in m["hits"] for i in row[1:3]}
aliases=Path(read(OLD/"integrity.json")["db"]).parent/"jsonl/person_aliases.jsonl"
from hashlib import sha256
assert sha256(aliases.read_bytes()).hexdigest()==read(OLD/"integrity.json")["tables"]["person_aliases"]
names={x["surface"] for x in map(json.loads,aliases.read_bytes().splitlines())
       if x["identity_category"] in ("individual","unresolved") and len(x["surface"] or "")>=2}
pattern=re.compile(r"(?<![א-ת])(?:"+"|".join(map(re.escape,sorted(names,key=lambda x:(-len(x),x))))+r")(?![א-ת])")
tests={}
for i,edits,words in [(22,[],["אם","לא","חייב"]),(188,[(27,32,"שמואל")],["חייב","לאו"]),
                      (50,[(16,24,"ר' אלעזר")],["אם","לא"])]:
    assert i in displayed and views[i][:4]==index[i]
    text,old=views[i][-2:]
    masked=pattern.sub(" ",text)
    assert " ".join(re.sub("[^א-תa-zA-Z0-9 ]"," ",re.sub("[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c7]","",masked)).split())==old
    lost={m.group():m.span() for m in pattern.finditer(text) if m.group() in words}
    assert set(lost)==set(words)
    result,audit=check(text,edits,protect=lost.values(),kind="paraphrase")
    assert all(result.count(w)==text.count(w) for w in words)
    tests[i]=dict(lost_alias_intervals=lost,trace=audit)
receipt=dict(rejections=rejected,exposed=tests,normalization="identity",offsets="Unicode code points, half-open",
             digest_domain="UTF-8 field values, no BOM",outcome="PASS")
(OUT/"RENDERER_TESTS.json").write_bytes((json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode())
print("PASS",len(rejected),"rejections",len(tests),"exposed regressions")
