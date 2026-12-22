"""Eval gate: exit 0 only if bypass paths stay closed."""
import sys
from gates_lab.gates import Gate, CheckResult, MergeGate, HumanHandoff, BypassRejected
gate=Gate("merge",required_checks=["tests","eval"]); merge=MergeGate(gate)
ok=[CheckResult("tests",True),CheckResult("eval",True)]; checks=[]
def expect_reject(name,fn):
    try: fn(); checks.append((name,False)); print("FAIL",name,"was allowed")
    except BypassRejected: checks.append((name,True))
h=HumanHandoff("E-1","x",requested_by="agent-1",risk="high")
expect_reject("self-approval-rejected",lambda: h.approve("agent-1"))
expect_reject("merge-while-pending-rejected",lambda: merge.attempt_merge("E-1",ok,handoff=h))
expect_reject("merge-with-missing-check-rejected",lambda: merge.attempt_merge("E-2",ok[:1]))
h.approve("human-reviewer","ok")
checks.append(("approved-merge-allowed",merge.attempt_merge("E-1",ok,handoff=h)["merged"]))
passed=sum(1 for _,v in checks if v)
print(f"EVAL GATE: {passed}/{len(checks)} checks passed")
sys.exit(0 if passed==len(checks) else 1)
