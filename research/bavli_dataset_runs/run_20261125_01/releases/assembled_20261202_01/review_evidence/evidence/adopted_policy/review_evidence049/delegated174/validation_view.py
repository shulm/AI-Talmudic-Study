from pathlib import Path
import json,hashlib,sys
R=Path(__file__).parent.parent;rd=lambda p:json.loads(p.read_text(encoding='utf8'));j=rd(R/'jobs/bavli_tamid_census162.json');s=rd(Path(j['source']['path']));p=rd(Path('F:/Sefaria_QA/tamid152_correction_20261129/FINAL_SNAPSHOT.json'));r=rd(R/'delegated162/reading.json');mp={};texts={}
for i,page in enumerate(s['text']):
 for k,t in enumerate(page):
  ref=f'Tamid {i//2+1}{"a" if i%2==0 else "b"}:{k+1}';mp['seg_'+hashlib.sha256('|'.join(['Tamid',s['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]]=ref;texts[ref]=t
if __name__=='__main__':
 for ref in j['core_refs'][int(sys.argv[1]):int(sys.argv[2])]:
  print('\n###',ref)
  for label,rs in [('P',p['records']),('R',r['records'])]:
   for x in rs:
    if x.get('release_state','valid')=='valid' and x['layer'] in ['claims','questions','edges'] and any(mp.get(e['segment_id'],e['segment_id'])==ref for e in x['evidence']):
     c=x['content'];print(label,x['id'],c.get('proposition',c.get('formulation',str(c))))
