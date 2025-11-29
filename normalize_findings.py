import json
import os

normalized = []

semgrep_path = "semgrep-report.json"
if os.path.exists(semgrep_path):
    with open(semgrep_path) as f:
        semgrep_data = json.load(f)

    for issue in semgrep_data.get("results", []):
        normalized.append({
            "tool": "semgrep",
            "file": issue.get("path"),
            "line": issue.get("start"),
            "rule": issue.get("check_id"),
            "message": issue.get("extra", {}).get("message"),
            "severity": issue.get("extra", {}).get("severity")
        })
else:
    print(f"[Warning] File not found: {semgrep_path}")

trivy_path = "trivy-report.json"
if os.path.exists(trivy_path):
    with open(trivy_path) as f:
        trivy_data = json.load(f)

    for result in trivy_data.get("Results", []):
        target = result.get("Target")
        for vuln in result.get("Vulnerabilities", []):
            normalized.append({
                "tool": "trivy",
                "target": target,
                "vulnerability_id": vuln.get("VulnerabilityID"),
                "package_name": vuln.get("PkgName"),
                "severity": vuln.get("Severity"),
                "description": vuln.get("Description")
            })
else:
    print(f"[Warning] File not found: {trivy_path}")

with open("findings.json", "w") as f:
    json.dump(normalized, f, indent=2)

print("findings.json created successfully!")
