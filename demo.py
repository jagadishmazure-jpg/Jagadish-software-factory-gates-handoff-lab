"""Offline demo: fictional NorthHarvest change through gates and handoff."""
from gates_lab.gates import Gate, CheckResult, MergeGate, HumanHandoff, BypassRejected
gate=Gate("merge",required_checks=["tests","security-scan","eval"])
merge=MergeGate(gate)
results=[CheckResult("tests",True),CheckResult("security-scan",True),CheckResult("eval",True)]
print("gate verdict:",gate.evaluate(results))
h=HumanHandoff("H-101","Allergen label rule change",requested_by="agent-1",risk="high")
try: h.approve("agent-1","self approve")
except BypassRejected as e: print("REJECTED self-approval:",e)
try: merge.attempt_merge("NH-301",results,handoff=h,actor="agent-1")
except BypassRejected as e: print("REJECTED merge before approval:",e)
h.approve("priya-reviewer","evidence and eval reviewed")
print("handoff:",h.status,"by",h.decided_by)
print("merge:",merge.attempt_merge("NH-301",results,handoff=h,actor="agent-1"))
print("audit:",merge.audit)
