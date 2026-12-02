"""Read-only canonical gate reproduction; writes only this external receipt."""
import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
G=Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_integration_release_v2_1_1/admission211.py")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(n):return json.loads((O/n).read_text("utf-8-sig"))
assert sha(G)=="11d075b6c1298ebc5891b89979ed6df8b95859c2d4003248f4eb65ed19a147c4"
assert sha(O/"CONTEXT_AUTHORIZED_001.json")=="04c3a9533c9974c58e039c195f78ea02bb5844c736fb6637c2ec26422702befa"
assert sha(O/"RECEIPT_proposed_v3.json")=="d77610d49b3654ed04bc4b61c163a980baab5f9c48e3a9a490332fb7799a2164"
assert sha(O/"TAMID_POLICY_ADOPTION_001.json")=="c97b56f60150d72fbf1a290d81b64df04979a3c41d70f1d6f330a72ffcb06406"
assert sha(O/"TAMID_GATE_EVALUATION_AUTHORIZATION_001.json")=="0354c6197b6f69ee21ac49ed79c404776dc39ddf45f32288a7079b4c4fbc528d"
context=rd("CONTEXT_AUTHORIZED_001.json");inventory=rd("TRUSTED_EVIDENCE_INVENTORY_PROPOSED.json")
for row in inventory["files"]:assert sha(O/row["path"])==row["sha256"]
assert context["approved_evidence_sha256"]==[x["sha256"] for x in inventory["files"]] and context["admission_hold"] is False
spec=importlib.util.spec_from_file_location("gate211",G);gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
result=gate.validate_admission(rd("RECEIPT_proposed_v3.json"),context,O)
assert result==rd("ACTUAL_GATE_RESULT_001.json")["result"]
(O/"GATE_REPRODUCTION.json").write_text(json.dumps(dict(status="EXACT_REPRODUCTION",result=result,gate_sha256=sha(G),actual_result_sha256=sha(O/"ACTUAL_GATE_RESULT_001.json")),ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(dict(status=result["status"],errors=result["errors"],core_admitted=result["core_admitted"],ml_eligible=result["ml_eligible"])))
