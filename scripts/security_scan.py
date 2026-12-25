"""CI-only scanners: redacted findings, fail on high severity and unreviewed secrets."""
import json
import hashlib
import subprocess
import tempfile
from pathlib import Path


# Individually reviewed source-line fingerprints, not file or rule exclusions.
# Public commit reference, public synthetic commitment, and noncredential test fixtures.
REVIEWED_LINES = {
    (".github/workflows/offline-ci.yml", "Hex High Entropy String", 37976636770719910162471972279500150712623866012062712915577469883143555193143),
    ("static/js/offline.js", "Hex High Entropy String", 85107252337516210972860237277322054393396094730441005740065105807063467185197),
    ("tests/test_gateway.py", "Secret Keyword", 65449967171422404750062311319569522602575089705588883812573822402890763584219),
    ("tests/test_legendary_api.py", "Secret Keyword", 108317092671893394241129910408460232342102542476798146689465468334725418996610),
    ("tests/test_v4_operational_recovery.py", "Secret Keyword", 11104694720019486706238627444660581585855437482821229573324635203694937588112),
    ("tests/test_v4_security_api.py", "Secret Keyword", 33079094579307267423281231533706458472158290676813464112904142197510286369951),
    ("tests/test_v4_security_api.py", "Secret Keyword", 94246647707298241490358062768413940380112844103017627731580969151778759808009),
}


def reviewed(candidate):
    line = Path(candidate["file"]).read_text(encoding="utf-8").splitlines()[candidate["line"]-1]
    fingerprint = int.from_bytes(hashlib.sha256(line.rstrip().encode()).digest(), "big")
    return (candidate["file"], candidate["type"], fingerprint) in REVIEWED_LINES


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
    for candidate in candidates:
        candidate["reviewed_fixture"] = reviewed(candidate)
    unreviewed = [candidate for candidate in candidates if not candidate["reviewed_fixture"]]
    (report_dir / "secrets.json").write_text(json.dumps({"scope": "tracked working tree", "findings": candidates}, indent=2))
    high = [issue for issue in findings if issue["issue_severity"] == "HIGH"]
    print(f"Bandit: {len(python_files)} files / {len(findings)} findings / {len(high)} high")
    print(f"Secret detector: {len(candidates)} candidates / {len(unreviewed)} unreviewed")
    for issue in findings:
        if issue["issue_severity"] not in ("MEDIUM", "HIGH"):
            continue
        print(json.dumps(issue))
    for candidate in candidates:
        print(json.dumps(candidate))
    if high or unreviewed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
