import unittest
from gates_lab.gates import Gate, CheckResult, MergeGate, HumanHandoff, BypassRejected

def ok_results():
    return [CheckResult("tests",True),CheckResult("security-scan",True),CheckResult("eval",True)]
class TestGates(unittest.TestCase):
    def setUp(self):
        self.gate=Gate("merge",required_checks=["tests","security-scan","eval"])
        self.merge=MergeGate(self.gate)
    def test_gate_passes_when_all_required_pass(self):
        self.assertTrue(self.gate.evaluate(ok_results())["passed"])
    def test_missing_check_fails_gate(self):
        v=self.gate.evaluate(ok_results()[:2]); self.assertFalse(v["passed"]); self.assertEqual(v["missing"],["eval"])
    def test_failed_check_fails_gate(self):
        r=ok_results(); r[0]=CheckResult("tests",False,"3 failures")
        self.assertEqual(self.gate.evaluate(r)["failed"],["tests"])
    def test_merge_allowed_with_evidence_and_approval(self):
        h=HumanHandoff("H-1","label rule change",requested_by="agent-1",risk="high")
        h.approve("priya-reviewer","evidence reviewed")
        out=self.merge.attempt_merge("NH-201",ok_results(),handoff=h,actor="agent-1")
        self.assertTrue(out["merged"])
    def test_merge_rejected_when_check_missing(self):
        with self.assertRaises(BypassRejected): self.merge.attempt_merge("NH-202",ok_results()[:1])
    def test_merge_rejected_while_handoff_pending(self):
        h=HumanHandoff("H-2","x",requested_by="agent-1")
        with self.assertRaises(BypassRejected): self.merge.attempt_merge("NH-203",ok_results(),handoff=h)
    def test_merge_rejected_after_handoff_rejection(self):
        h=HumanHandoff("H-3","x",requested_by="agent-1"); h.reject("sam-reviewer","not ready")
        with self.assertRaises(BypassRejected): self.merge.attempt_merge("NH-204",ok_results(),handoff=h)
    def test_self_approval_bypass_rejected(self):
        h=HumanHandoff("H-4","x",requested_by="agent-1")
        with self.assertRaises(BypassRejected): h.approve("agent-1","looks fine to me")
        self.assertEqual(h.status,"pending")
    def test_self_rejection_also_rejected(self):
        h=HumanHandoff("H-5","x",requested_by="agent-1")
        with self.assertRaises(BypassRejected): h.reject("agent-1")
    def test_double_decision_rejected(self):
        h=HumanHandoff("H-6","x",requested_by="agent-1"); h.approve("sam-reviewer")
        with self.assertRaises(BypassRejected): h.approve("priya-reviewer")
    def test_bypass_attempt_is_audited(self):
        h=HumanHandoff("H-7","x",requested_by="agent-1")
        try: h.approve("agent-1")
        except BypassRejected: pass
        self.assertTrue(any("BYPASS REJECTED" in a for a in h.audit))
    def test_merge_audit_records_rejection(self):
        try: self.merge.attempt_merge("NH-205",[])
        except BypassRejected: pass
        self.assertTrue(any("MERGE REJECTED" in a for a in self.merge.audit))
if __name__=="__main__": unittest.main()
