"""CI-only scanners: redacted findings, fail on high severity and unreviewed secrets."""
import json
import subprocess
import tempfile
from pathlib import Path


def main():
    files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    python_files = [name for name in files if name.endswith(".py") and Path(name).is_file()]
    report_dir = Path("security-evidence")
    report_dir.mkdir(exist_ok=True)
    if not python_files:
        raise RuntimeError("No tracked Python sources found")
    with tempfile.TemporaryDirectory() as directory:
        raw = Path(directory) / "report.json"
        bandit = subprocess.run(["bandit", "-f", "json", "-o", str(raw), *python_files],
                                capture_output=True, text=True)
        if bandit.returncode not in (0, 1) or not raw.is_file():
            # Error type and exit code only; stdout/stderr can include source fragments.
            raise RuntimeError(f"Bandit report unavailable (exit {bandit.returncode})")
        data = json.loads(raw.read_text())
    if data.get("errors"):
        raise RuntimeError("Bandit could not inspect all Python files")
    findings = [{key: issue[key] for key in ("filename", "line_number", "test_id",
                 "issue_severity", "issue_confidence")} for issue in data["results"]]
    (report_dir / "bandit.json").write_text(json.dumps({"files": len(python_files), "findings": findings}, indent=2))
    scan = subprocess.run(["detect-secrets", "scan"], capture_output=True, text=True, check=True)
    results = json.loads(scan.stdout)["results"]
    # Never log candidate values or hashes. Review exact individual findings before adding an exception.
    candidates = [{"file": name, "line": item["line_number"], "type": item["type"]}
                  for name, items in results.items() for item in items]
    (report_dir / "secrets.json").write_text(json.dumps({"scope": "tracked working tree", "findings": candidates}, indent=2))
    high = [issue for issue in findings if issue["issue_severity"] == "HIGH"]
    print(f"Bandit: {len(python_files)} files / {len(findings)} findings / {len(high)} high")
    print(f"Secret detector: {len(candidates)} unreviewed candidates")
    for issue in high:
        print(json.dumps(issue))
    for candidate in candidates:
        print(json.dumps(candidate))
    if high or candidates:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
