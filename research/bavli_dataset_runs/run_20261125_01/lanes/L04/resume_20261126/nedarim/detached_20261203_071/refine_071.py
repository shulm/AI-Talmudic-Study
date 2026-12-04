"""Preserve original proposal; make source-based identity refinement additively."""
from author_071 import HERE,r
import copy
p=r.read(HERE/'proposal_071.json'); q=copy.deepcopy(p)
for row in q['records']:
 if row['id']=='nd.r071.mistake.u':row['content']['textual_voice']='anonymous quoted teaching'
 if row['id']=='nd.r071.mistake.a':
  row['content'].update(surface='anonymous quoted teaching',role='anonymous',candidates=[])
 if row['id']=='nd.r071.mistake.p':row['content']['holder_candidates']=[]
r.immutable(HERE/'proposal_071b.json',r.encoded(q))
r.immutable(HERE/'REVISION_LINEAGE.json',r.encoded(dict(original_proposal_sha256=r.sha(r.encoded(p)),revised_proposal_sha256=r.sha(r.encoded(q)),reason='Anonymous quoted teaching is a textual voice, not a named authority candidate. Rabbi Abba remains separately scoped as the objector/reporter. Original proposal bytes preserved; neither version submitted.',changed_ids=['nd.r071.mistake.a','nd.r071.mistake.p'])))
print(r.sha(r.encoded(q)))
