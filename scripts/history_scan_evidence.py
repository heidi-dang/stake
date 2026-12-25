"""Sanitize Gitleaks output and reject scans that did not inspect history."""
import json
import re
import sys
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def unchanged_commits():
    # First-parent merge diffs plus reachable side-parent commits cover all
    # tree changes. Commits with identical first-parent trees add no bytes.
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise RuntimeError("History checkout is shallow")
    unchanged = []
    for row in git("rev-list", "--all", "--parents").splitlines():
        commit, *parents = row.split()
        if parents and git("rev-parse", commit+"^{tree}") == git("rev-parse", parents[0]+"^{tree}"):
            unchanged.append(commit)
    return unchanged


def main():
    raw, status, blob_status = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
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
    blob_scope = json.loads((target / "blob-scope.json").read_text())
    blob_entries = json.loads((raw / "blob-report.json").read_text())
    if not isinstance(blob_entries, list) or blob_scope["commits"] != expected or blob_scope["distinct_blob_paths"] <= 0:
        raise RuntimeError("Incomplete supplementary tree scan")
    blob_findings = [{key: item.get(key) for key in ("RuleID", "File", "StartLine")} for item in blob_entries]
    unchanged = unchanged_commits()
    minimum = expected-len(unchanged)
    evidence = {"reachable_commits": expected, "scanned_commits": max(counts),
                "unchanged_first_parent_tree_commits": unchanged, "minimum_changed_commits": minimum,
                "scanner_exit": status, "findings": findings, "blob_scope": blob_scope,
                "blob_scan_exit": blob_status, "blob_findings": blob_findings}
    (target / "history-scan.json").write_text(json.dumps(evidence, indent=2))
    print(f"History scan: {max(counts)}/{expected} commits, {len(unchanged)} identical first-parent trees, {len(findings)} findings, exit {status}")
    for finding in findings:
        print(json.dumps(finding))
    print(f"Supplementary all-tree scan: {blob_scope['distinct_blob_paths']} distinct blob paths; {len(blob_findings)} findings; exit {blob_status}")
    for finding in blob_findings:
        print(json.dumps(finding))
    # The patch scan count need not include commits with no emitted patch; the
    # independently enumerated all-tree scan now supplies content coverage.
    if status or findings or blob_status or blob_findings or max(counts) > expected:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
