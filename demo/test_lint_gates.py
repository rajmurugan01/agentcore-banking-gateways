#!/usr/bin/env python3
"""Gate test for lint_policies.py: the banker refund permit must be rejected without the approval forbid and
accepted with it. Run: make test-lint (also in CI)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lint_policies as lint

ROOT = pathlib.Path(__file__).resolve().parent.parent / "policies"
banker = (ROOT / "disputes-banker.cedar").read_text()
gate = (ROOT / "disputes-refund-needs-approval.dw").read_text()
fixture = (ROOT / "fixtures" / "broken-banker-refund.cedar").read_text()

checks = {
    "banker refund permit REJECTED with no approval forbid": bool(lint.permits_without_owner_check(banker, False)),
    "banker refund permit ACCEPTED with the approval forbid": not lint.permits_without_owner_check(banker, True),
    "approval forbid is recognised as the gate": lint.has_approval_gate([gate]),
    "a forbid without the approval check is NOT the gate": not lint.has_approval_gate(['forbid (principal, action == AgentCore::Action::"disputes___refund", resource);']),
    "the reject forbid alone is NOT the gate": not lint.has_approval_gate(["forbid (" + gate.split("forbid (")[-1]]),
    "approval forbid with the negation removed is NOT the gate": not lint.has_approval_gate([gate.split("forbid (")[0] + "forbid (" + gate.split("forbid (")[1].replace("!(formerly", "(formerly")]),
    "broken-banker-refund fixture still fails even with the gate present": bool(lint.permits_without_owner_check(fixture, False)),
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
sys.exit(0 if all(checks.values()) else 1)
