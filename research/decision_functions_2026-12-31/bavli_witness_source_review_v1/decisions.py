"""Coordinator coding of paired findings. Inputs exclude outcomes."""
from freeze import *
review=read(out/'REFERENCE_RECEIPT.json')
# Case-by-case reasons from the paired role, scope and necessary context assessments.
reasons={
44171:('unresolved','local_holder_abbreviation_and_unresolved_neighbors'),
9393:('invalid','questioner_not_competing_holder'),
9707:('invalid','responses_to_objections_no_competing_menu'),
35583:('invalid','necessary_prior_context'),
47222:('invalid','separate_statement_not_on_shared_menu'),
13567:('unresolved','condition_specific_scope_not_settled'),
36067:('unresolved','local_holder_unresolved_neighbors'),
44363:('unresolved','local_holder_unresolved_neighbors'),
56875:('unresolved','local_holder_cross_family_identity_open'),
48869:('invalid','necessary_prior_context'),
13978:('invalid','presents_other_dispute_and_necessary_prior_context'),
11593:('invalid','narrative_exegesis_outside_scope')}
rows1=[]
for f in families:
    j=subset.index(f) if f in subset else None
    for a in f['observations']:
        event=a['event']
        state,reason=reasons.get(event,('unopened','no_focal_review'))
        assert (state!='unopened')==(j in range(8))
        if j in (2,5,6):assert review['cases'][j]['joint_prior']
        rows1.append(dict(case=j,family=f['family'],problem=f['problem'],event=event,person=a['person'],block=f['block'],cohort=['background','development','evaluation'][(blocks.index(f['block'])+1)//2],origin=a['origin'],status=state,reason=reason,identity='unconfirmed' if event in reasons else 'unreviewed',merge=None))
(out/'ELIGIBILITY_AND_IDENTITY.jsonl').write_bytes(b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in rows1))
