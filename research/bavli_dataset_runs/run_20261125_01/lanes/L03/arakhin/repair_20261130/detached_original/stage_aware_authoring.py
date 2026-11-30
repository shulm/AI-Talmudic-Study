"""Prospective preparation helper; no schema migration or production writes."""
GENERIC = {'asserted locally', 'source assertion; not independently reviewed'}


def position_content(*, claim_id, holder_candidates, question_id, conditions,
                     local_status, source_stage, voice, initial_refs,
                     disposition_refs, continuation_limit, assertion_mode):
    if not local_status.strip() or local_status.strip().lower() in GENERIC:
        raise ValueError('Explicit source-derived stage status required; generic default prohibited')
    if local_status.strip().lower() == assertion_mode.strip().lower():
        raise ValueError('Assertion-mode copying is not a source-derived status explanation')
    if not holder_candidates or not source_stage.strip() or not voice.strip() or not initial_refs:
        raise ValueError('Holder, stage, voice and exact initial references required')
    if not disposition_refs and not continuation_limit.strip():
        raise ValueError('Disposition references or explicit continuation limit required')
    content = dict(claim_id=claim_id,holder_candidates=holder_candidates,question_id=question_id,
                   conditions=conditions,local_status=local_status)
    decision = dict(source_stage=source_stage,voice=voice,initial_refs=initial_refs,
                    disposition_refs=disposition_refs,continuation_limit=continuation_limit,
                    mechanical_only=True,independent_review_required=True)
    return content, decision
