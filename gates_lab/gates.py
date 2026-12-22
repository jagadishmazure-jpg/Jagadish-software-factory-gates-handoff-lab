"""Gate checks, merge gate, and human handoff with bypass rejection.

Rule that matters: an agent (or any requester) can never approve its
own work, and a merge cannot happen while a required check fails or a
required human approval is missing. Attempts to bypass are rejected
and recorded, not silently ignored.
"""
from dataclasses import dataclass, field

class BypassRejected(Exception):
    """Raised on self-approval or merge without required evidence."""

@dataclass
class CheckResult:
    name: str; passed: bool; detail: str = ""

@dataclass
class Gate:
    name: str
    required_checks: list = field(default_factory=list)
    def evaluate(self, results):
        by_name={r.name:r for r in results}
        missing=[c for c in self.required_checks if c not in by_name]
        failed=[c for c in self.required_checks if c in by_name and not by_name[c].passed]
        return {"gate":self.name,"passed":not missing and not failed,
                "missing":missing,"failed":failed}

@dataclass
class HumanHandoff:
    """A request for a human decision. Requester != approver, always."""
    handoff_id: str; summary: str; requested_by: str
    risk: str = "normal"          # normal | high
    status: str = "pending"       # pending | approved | rejected
    decided_by: str = ""
    reason: str = ""
    audit: list = field(default_factory=list)
    def approve(self, approver, reason=""):
        if approver==self.requested_by:
            self.audit.append(f"BYPASS REJECTED self-approval by {approver}")
            raise BypassRejected("requester cannot approve their own handoff")
        if self.status!="pending":
            raise BypassRejected(f"handoff already {self.status}")
        self.status="approved"; self.decided_by=approver; self.reason=reason
        self.audit.append(f"approved by {approver}: {reason}")
        return self
    def reject(self, approver, reason=""):
        if approver==self.requested_by:
            self.audit.append(f"BYPASS REJECTED self-rejection by {approver}")
            raise BypassRejected("requester cannot decide their own handoff")
        if self.status!="pending":
            raise BypassRejected(f"handoff already {self.status}")
        self.status="rejected"; self.decided_by=approver; self.reason=reason
        self.audit.append(f"rejected by {approver}: {reason}")
        return self

class MergeGate:
    """Merge is allowed only when checks pass AND handoff (if any) approved."""
    def __init__(self, gate):
        self.gate=gate; self.audit=[]
    def attempt_merge(self, change_id, results, handoff=None, actor="agent"):
        verdict=self.gate.evaluate(results)
        if not verdict["passed"]:
            self.audit.append(f"MERGE REJECTED {change_id} missing={verdict['missing']} failed={verdict['failed']}")
            raise BypassRejected(f"gate '{self.gate.name}' not passed: {verdict}")
        if handoff is not None and handoff.status!="approved":
            self.audit.append(f"MERGE REJECTED {change_id} handoff {handoff.status}")
            raise BypassRejected(f"human handoff is {handoff.status}, not approved")
        if handoff is not None and actor==handoff.requested_by and handoff.risk=="high" and actor==handoff.decided_by:
            raise BypassRejected("high-risk change cannot be self-approved and self-merged")
        self.audit.append(f"MERGED {change_id} by {actor}")
        return {"change_id":change_id,"merged":True,"gate":verdict}
