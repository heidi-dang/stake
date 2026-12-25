"""Sanitize Gitleaks output and reject scans that did not inspect history."""
import json
import re
import sys
from pathlib import Path


def main():
    raw, status = Path(sys.argv[1]), int(sys.argv[2])
    target = Path("history-security-evidence")
    log = (raw / "scan.log").read_text(errors="replace")
    # Gitleaks can exit successfully after git-log failures; require positive
    # commit count as well as an actual report and successful scanner status.
    counts = [int(value) for value in re.findall(r"(\d+)\s+commits?\s+scanned", log)]
    expected = int((target / "reachable-commits.txt").read_text())
    report = raw / "report.json"
    if not counts or not max(counts) or not report.is_file():
        raise RuntimeError(f"History scanner did not establish coverage (status {status})")
    entries = json.loads(report.read_text())
    if not isinstance(entries, list):
        raise RuntimeError("Malformed history scanner report")
    findings = [{key: item.get(key) for key in ("RuleID", "File", "Commit", "StartLine")}
                for item in entries]
    evidence = {"reachable_commits": expected, "scanned_commits": max(counts),
                "scanner_exit": status, "findings": findings}
    (target / "history-scan.json").write_text(json.dumps(evidence, indent=2))
    print(f"History scan: {max(counts)}/{expected} commits, {len(findings)} findings, exit {status}")
    for finding in findings:
        print(json.dumps(finding))
    if status or findings or max(counts) != expected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
