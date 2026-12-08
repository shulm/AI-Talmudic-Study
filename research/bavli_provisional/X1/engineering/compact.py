"""Detached FAST V2 mechanical validator/exporter. Never submits canonical data."""
import json,hashlib,pathlib,argparse
LAYERS=('structure','utterances','claims','attributions','questions','positions','edges','reconciliation')
KINDS={'question','claim','position','utterance','attribution','edge','uncertainty','boundary'}
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def validate(ir,packet):
 need(ir.get('source_sha256')==packet['source_sha256'],'source hash mismatch')
 src={x['id']:x for x in packet['core']+packet['context']};core={x['id'] for x in packet['core']};rows=[];coverage=[];seen=set();unitids=set()
 for u in ir['units']:
  need(isinstance(u.get('id'),str) and u['id'] not in unitids,'duplicate/missing unit id');unitids.add(u['id']);ids=u['source_ids'];need(ids and len(ids)==len(set(ids)) and set(ids)<=core,'invalid unit source scope');need(not seen.intersection(ids),'duplicate core assignment');seen.update(ids)
  need(all(isinstance(u.get(k),str) and u[k].strip() for k in ('title_he','summary_he')),'missing authored Hebrew title/summary');need(type(u.get('source_read')) is bool,'explicit source_read required')
  atoms=u['atoms'];local={a['id'] for a in atoms};need(len(local)==len(atoms),'duplicate atom id');stable={i:'fv2_'+sha(enc([packet['source_sha256'],u['id'],ids,i]))[:24] for i in local}
  for a in atoms:
   need(a['kind'] in KINDS,'unknown atom kind');need(isinstance(a.get('text'),str) and a['text'].strip(),'missing semantic text');need(a.get('origin') in ('source_explicit','editorial_inference','commentary_attributed'),'explicit origin required');need(a.get('status') and isinstance(a['status'],str),'authored status required');need(isinstance(a.get('roles'),list) and isinstance(a.get('conditions'),list),'authored roles/conditions lists required');need(a.get('evidence'),'missing exact source evidence');ev=[]
   for e in a['evidence']:
    need(e['source_id'] in src,'unknown source id');t=src[e['source_id']]['text'];q=e['quote'];need(isinstance(q,str) and q,'empty quote');matches=[i for i in range(len(t)) if t.startswith(q,i)];need(len(matches)==1,'quote absent or ambiguous');ev.append(dict(e,start_char=matches[0],end_char=matches[0]+len(q)))
   if a['origin']=='commentary_attributed':need(a.get('commentary_ref'),'commentary attribution required')
   rel=a.get('relations',[])
   for link in rel:need(link.get('type') and link.get('target') in local,'dangling relation')
   if a['kind']=='edge':need(a.get('from') in local and a.get('to') in local and a.get('relation'),'dangling edge')
   row=dict(a,id=stable[a['id']],local_id=a['id'],unit_id=u['id'],evidence=ev,relations=[dict(z,target=stable[z['target']]) for z in rel],review_state='unreviewed',ml_eligible=False)
   if a['kind']=='edge':row.update(source=stable[a['from']],target=stable[a['to']])
   rows.append(row)
  need(set(u['passes'])==set(LAYERS),'all eight authored pass declarations required')
  for layer,p in u['passes'].items():
   need(p.get('state') in ('completed','abstained','not_started'),'invalid declared state');need(isinstance(p.get('rationale'),str) and p['rationale'].strip(),'empty pass rationale');aids=p.get('atoms',[]);need(isinstance(aids,list) and set(aids)<=local,'pass references unknown atoms');need(p.get('result') in ('records_found','none_found_after_pass','not_applicable','unresolved','not_started'),'invalid pass result')
   if p['state']=='completed':
    need(u['source_read'],'completed pass without declared source reading');need(p['result'] in ('records_found','none_found_after_pass','not_applicable'),'completed unresolved pass');need(bool(aids)==(p['result']=='records_found'),'empty declared records_found pass or zero-result with atoms')
   else:need(p['result'] in ('unresolved','not_started'),'unfinished pass claims completed result')
   for sid in ids:coverage.append(dict(source_id=sid,unit_id=u['id'],layer=layer,declared_state=p['state'],declared_result=p['result'],rationale=p['rationale'],atom_ids=[stable[x] for x in aids],source_read_declared=u['source_read'],independent_qualification=False))
 need(seen==core,'missing core units')
 return {'A':{'integrity':'PASS','source_coordinates':len(core),'source_read_declared':sum(len(u['source_ids']) for u in ir['units'] if u['source_read']),'coverage_is_authored_not_inferred':True},'B':{'status':'AI_PROVISIONAL_UNREVIEWED','atoms':rows,'coverage':coverage},'C':{'qualified':False,'admitted':False,'ml_eligible':False},'units':ir['units']}
def export(ir,packet,out):
 result=validate(ir,packet);out=pathlib.Path(out);need(not out.exists(),'output must be new isolated directory');out.mkdir(parents=True)
 for name,value in [('atoms.json',result['B']['atoms']),('coverage.json',result['B']['coverage']),('status.json',{k:v for k,v in result.items() if k in ('A','C')}),('compact_ir.json',ir)]: (out/name).write_bytes(enc(value))
 units=out/'per_unit';units.mkdir()
 for u in result['units']:(units/(sha(enc(u['id']))[:20]+'.json')).write_bytes(enc(u))
 manifest={'format':'fast-v2-detached-0.1','source_sha256':packet['source_sha256'],'packet_sha256':sha(enc(packet)),'ir_sha256':sha(enc(ir)),'canonical_adapter':False,'files':{str(p.relative_to(out)).replace('\\','/'):sha(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file()}}
 (out/'manifest.json').write_bytes(enc(manifest));return manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('ir');p.add_argument('packet');p.add_argument('output');a=p.parse_args();print(json.dumps(export(json.loads(pathlib.Path(a.ir).read_bytes()),json.loads(pathlib.Path(a.packet).read_bytes()),a.output)))
