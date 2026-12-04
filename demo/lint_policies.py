#!/usr/bin/env python3
"""Offline policy lint, runs in CI with no AWS access.

Rule: every permit in a REAL policy must bind the tool's customer_id argument to the verified token's username.
The broken fixtures must violate that rule, so the lint cannot quietly stop working. A permit that mentions
kyc_update in a real policy is also a failure (human-only tool stays default-deny).

Named exceptions (Part 1), both gated on the "banker" group, which acts for any customer so has no owner check:
(a) a permit for exactly disputes___human_approval; (b) a permit for get_disputed_transaction and refund, allowed
ONLY when the policy set also holds a forbid that makes refund need an earlier approval (formerly within ...
human_approval). The banker fixture has the refund permit with no such forbid, and the lint must still fail it.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "policies"
OWNER = 'context.input.customer_id == principal.getTag("username")'


BANKER = 'principal.getTag("cognito:groups") like "*\\"banker\\"*"'
APPROVAL_ONLY = 'action == AgentCore::Action::"disputes___human_approval"'


def banker_approval(stmt):
    return BANKER in stmt and APPROVAL_ONLY in stmt


def banker_refund_gated(stmt, approval_gate):
    return approval_gate and BANKER in stmt and 'disputes___refund' in stmt and 'service___' not in stmt


def has_approval_gate(texts):
    """True only if one Dogwood statement (policies/*.dw) forbids refund unless an earlier human_approval with
    decision "approve" exists. Checked per statement: the reject forbid alone must not count."""
    for text in texts:
        code = re.sub(r"//[^\n]*", "", text)
        for stmt in re.split(r"(?=\bforbid\s*\()", code):
            if not stmt.startswith("forbid") or 'disputes___refund' not in stmt:
                continue
            m = re.search(r"!\s*\(\s*formerly within[^{]*disputes___human_approval[^{]*\{([^}]*)\}", stmt)
            if m and 'input.decision: "approve"' in m.group(1):
                return True
    return False


def permits_without_owner_check(text, approval_gate=False):
    stmts = [s for s in re.split(r"(?=\bpermit\s*\()", text) if s.lstrip().startswith("permit")]
    return [s for s in stmts if OWNER not in s and not banker_approval(s) and not banker_refund_gated(s, approval_gate)]


def main():
    real = sorted(ROOT.glob("*.cedar"))
    gate = has_approval_gate([p.read_text() for p in sorted(ROOT.glob("*.dw"))])
    bad = [p.name for p in real if permits_without_owner_check(p.read_text(), gate)]
    fixtures = sorted((ROOT / "fixtures").glob("*.cedar"))
    if len(list((ROOT / "fixtures").glob("*.cedar"))) < 3:
        print("FAIL: expected three broken fixtures")
        return 1
    silent = [p.name for p in fixtures if not permits_without_owner_check(p.read_text())]
    if silent:
        print(f"FAIL: fixtures no longer trip the lint, the lint is broken: {silent}")
        return 1
    if bad:
        print(f"FAIL: permit without an owner check in {bad}")
        return 1
    if any("service___kyc_update" in p.read_text() and "permit" in p.read_text() for p in real):
        print("FAIL: a real permit mentions kyc_update; it must stay default-deny")
        return 1
    print(f"ok: {len(real)} real policies pass (customer_id bound to the token, or a named banker exception), {len(fixtures)} fixtures still trip the lint")
    return 0


if __name__ == "__main__":
    sys.exit(main())
