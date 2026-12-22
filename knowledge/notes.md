# Knowledge notes — gates and handoff
- Gate = a named set of required checks. Merge gate = the last gate before code lands.
- Human handoff = a structured request for a human decision, with summary, risk and evidence.
- Separation of duties: requester, approver and (for high risk) merger are not the same identity.
- Azure-first production shape (shown, not run): branch protection + required status checks,
  Azure DevOps / GitHub environments with required reviewers, Entra ID identities,
  Key Vault for secrets, Application Insights + Log Analytics for the audit trail.
- Java comparison: `CheckResult`/`HumanHandoff` dataclasses are like Java records;
  `BypassRejected` is like a domain exception thrown by a policy service.
