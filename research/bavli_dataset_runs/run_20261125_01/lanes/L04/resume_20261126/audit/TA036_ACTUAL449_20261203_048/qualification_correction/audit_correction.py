import json,hashlib,subprocess,re
from pathlib import Path
O=Path(__file__).resolve().parent;A=O.parent;R=A.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');B=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';C='420440070734fc30e16931643482cd995e9be9a3';h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();rd=lambda p:json.loads(Path(p).read_text('utf8'));pins={};gitbindings={}
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def pin(p,v=None):
 x=h(p);assert v is None or x==v,str(p);pins[str(p)]=x;return x
def blob(p):
 rel=p.relative_to(W).as_posix();data=subprocess.check_output(['git','-C',str(W),'show',C+':'+rel]);assert data==p.read_bytes();gitbindings[rel]=pin(p)
original={p.name:h(p) for p in A.iterdir() if p.is_file()}
for mn in ['MANIFEST_PRELIMINARY.json','MANIFEST_FINAL.json']:
 for n,v in rd(A/mn)['files'].items():pin(A/n,v)
# Exhaustive script lines and JSON string values: numeric hashes and legitimate TA061 directory039 are not BB references.
pattern=re.compile(r'Original408|original408|415 and|038 N03801|039 correction|R01.{0,8}R04|shared S01|BB package only|Verify BB evidence')
occ=[]
def walk(x,path,file):
 if isinstance(x,dict):
  for k,v in x.items():walk(v,path+'/'+k,file)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,path+'/'+str(i),file)
 elif isinstance(x,str) and pattern.search(x):occ.append(dict(file=file,location=path,text=x))
for p in A.iterdir():
 if not p.is_file():continue
 if p.suffix=='.json':walk(rd(p),'',p.name)
 elif p.suffix=='.py':
  for i,line in enumerate(p.read_text('utf8').splitlines(),1):
   if pattern.search(line):occ.append(dict(file=p.name,location='line'+str(i),text=line))
assert len(occ)==5
pub=rd(A/'PUBLICATION_CHECKS_FINAL.json');pre=rd(A/'ACTUAL_PRELIMINARY_CHECKS.json');bindings=[]
for d,cap in [('delegated433_source_intake','TA060_SOURCE_INTAKE433_20261203_034'),('delegated439_intake','TA060_COMPARISON_INTAKE439_20261203_040'),('delegated444_intake','TA061_REPAIR_INTAKE444_20261203_041')]:
 for p in (R/d).iterdir():
  if not p.is_file():continue
  q=B/'audit'/cap/p.name;assert q.read_bytes()==p.read_bytes();pin(p);blob(q);rel=q.relative_to(W).as_posix();assert pub['all_verified_git_blobs'][rel]==h(p);bindings.append(dict(original=str(p),capture=rel,sha256=h(p),original449_git_hash_bound=True))
# Original449 did not dereference TA105 inherited pins; perform that missing bounded check now.
inh=B/'taanit/detached_20261203_060/INHERITED_QUALIFICATIONS.json';pin(inh,'3da487b18541019cd8596ef9c276da0b45fb9a2aaabbeff6d42f7fc125eb1654');blob(inh);inherited=rd(inh);history=[]
for row in inherited['records']:
 p=Path(row['path']);pin(p,row['sha256']);entry=dict(row)
 if p.is_relative_to(W):blob(p);entry['committed_exact']=True
 else:entry['local_frozen_binding_only']=True
 history.append(entry)
local=B/'audit/TA105_LOCAL_REVIEW_RESTRICTIONS.json';ta105=rd(local);commentary=[]
for e in ta105['commentary_evidence']:
 p=Path(e['path']);pin(p,e['sha256']);t=rd(p)['text']
 for ix in e['source_index']:t=t[ix]
 assert t[e['start_char']:e['end_char']]==e['quote'];commentary.append(e)
auth=pre['authority'];assert pub['qualification_scope']==auth['retained_qualifications']==pre['retained_limits'];assert set(auth['preserved_findings'])=={'R01','R02','U01','C01','G01','G02','G03'}
for dirname in ['TA060_COMPARISON_20261203_037','TA061_RECHECK_20261203_039']:
 for p in (B/'audit'/dirname).rglob('*'):
  if p.is_file():blob(p)
correction=dict(status='QUALIFICATION_COPY_ERROR_CORRECTED_ADDITIVELY_WITH_BOUNDED_DEPENDENCY_CHECK',original_files_conserved=original,invalidated_fields=['VERDICT_PRELIMINARY.json#/qualification_scope','VERDICT_FINAL.json#/qualifications'],copied_occurrences=occ,cause='Literal replacement failed to match mojibake en-dash in copied template prose. Both verdict qualification fields retained BB text; source scripts retain those two literals plus one BB comment. Technical path/hash assertions target TA.',affected_scope='Both preliminary and final qualification prose, both script literals, one script comment. No BB artifact used for actual replay/package checks. Initial blanket qualification-binding report was too broad: TA105 inherited dependencies were referenced but not dereferenced in449.',original_binding_evidence=bindings,original_checks_correct_TA_authority_limits=auth['retained_qualifications'],new_bounded_checks='Exact source433 capture-to-original equality and original Git pin correspondence explicitly rechecked; all439/countaddendum/444 likewise. TA060 inherited restriction pins now dereferenced; worktree artifacts checked at exact publication commit. Local405 manifest bound only. Local Rashi quote and edition hash verified; no new semantic rereview.',inherited_dependencies=history,ta105_findings=[{k:v for k,v in f.items() if k in ['id','category','finding','proposed_action','resolution_state']} for f in ta105['findings']],rashi_evidence=commentary,correct_qualification_scope=['TA-only actual successor a875a14c/761 owner3 and publication42044007; original433 source history,439 REWORK/count clarification and444 bounded repair preserved.','P01/P02 closure is comparator attribution only. Reader R01 ten anonymous voice labels, R02 status conflation, U01 immersion unresolved; C01,G01,G02,G03 context/granularity retained.','495 current dependency scope PASS does not cover four inherited out-of-window prose attribution scopes. No full-history typed-scope PASS.','TA105/TA101 shared errors, reader errors, unresolved voice and granularity retained. Rashi is additional nonblind commentary evidence, not original blind input or replacement source edition. Shared initial feared interpretation is not independent confirmation; visibility/exposure correction and original unpointed text remain distinct.','Reader initial496/effective553,94coreclaim occurrences not unique propositions, two transport failures and continuation through27a2 only retained. No context credit.','Original strict-scope failure, producer failure, shell-created empty RECHECK guard failure and reporting-only recovery preserved.','TA-only publication. ND071 frozen provenance explicitly UNPROMOTED; BB metadata outside scope; futureND072/BB040 not verified or promoted.','No new source/comparison credit, admission, eligibility expansion, human certification or full-tractate semantic certification.'],new_source_credit=0,new_comparison_credit=0,canonical_writes=0,admission=False)
save('CORRECTION.json',correction);save('EXACT_DEPENDENCY_BINDINGS.json',dict(pins=pins,git_commit=C,git_blobs=gitbindings));assert original=={p.name:h(p) for p in A.iterdir() if p.is_file()};save('MANIFEST.json',dict(kind='immutable449_qualification_correction',original_files=original,files={p.name:h(p) for p in O.iterdir() if p.is_file() and p.name!='MANIFEST.json'}));print('PASS',h(O/'MANIFEST.json'),h(O/'CORRECTION.json'),len(occ),len(gitbindings))
