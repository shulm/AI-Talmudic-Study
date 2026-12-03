"""Bounded prospective capture only. No admission assertion. Raw bytes stay outside Git."""
import argparse,json,hashlib,datetime,pathlib
p=argparse.ArgumentParser();p.add_argument('--session',required=True);p.add_argument('--agent-path',required=True);p.add_argument('--out',required=True);a=p.parse_args()
s=pathlib.Path(a.session).resolve();o=pathlib.Path(a.out).resolve()
assert str(s).lower().startswith(str(pathlib.Path('C:/Users/David/.codex/sessions/2026/12/03').resolve()).lower())
assert str(o).lower().startswith(str(pathlib.Path('F:/Sefaria_QA/tamid_continuation_20261203').resolve()).lower())
assert not o.exists(), 'immutable capture destination exists'
b=s.read_bytes();assert b.endswith(b'\n'), 'partial final event; retry later'
rows=[json.loads(l) for l in b.splitlines()];m=rows[0]['payload'];assert rows[0]['type']=='session_meta' and m.get('agent_path')==a.agent_path
h=lambda x:hashlib.sha256(x).hexdigest()
o.mkdir(parents=True);(o/'RAW_SESSION_PRIVATE.jsonl').write_bytes(b)
inv=[]
for n,r in enumerate(rows):
 v=r.get('payload',{}); raw=json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
 inv.append(dict(ordinal=n,event_type=r.get('type'),payload_type=v.get('type'),role=v.get('role'),timestamp=r.get('timestamp'),sha256=h(raw),byte_count=len(raw)))
report=dict(status='CAPTURED_REQUIRES_OBSERVER_REVIEW_NOT_EXPOSURE_PASS',session_id=m.get('id'),agent_path=a.agent_path,history_mode=m.get('history_mode'),forked_from_id=m.get('forked_from_id'),subagent_history_start_ordinal=m.get('subagent_history_start_ordinal'),captured_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_sha256=h(b),raw_bytes=len(b),event_count=len(rows),contains_compaction=any(r.get('type')=='compacted' for r in rows),events=inv,limitations=['Local authentic runtime log, not cryptographic platform attestation.','No claim of exhaustive hidden model inputs; observer must reconcile system/base instructions, developer/world state, all user messages, tools and returned content.','No raw logs in public Git; publish hash and reviewed redacted inventory.'])
(o/'CAPTURE_INVENTORY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(path=str(o),raw_sha256=h(b),events=len(rows))))
