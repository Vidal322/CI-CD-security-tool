import json

with open("semgrep-report.json") as f:
    semgrep_data = json.load(f)

with open("trivy-report.json") as f:
    trivy_data = json.load(f)

normalized = []
for issue in semgrep_data.get("results", []):
    normalized.append({
        "tool": "semgrep",
        "file": issue.get("path"),
        "line": issue.get("start"),
        "rule": issue.get("check_id"),
        "message": issue.get("extra", {}).get("message"),
        "severity": issue.get("extra", {}).get("severity")
    })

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

with open("findings.json", "w") as f:
    json.dump(normalized, f, indent=2)

print("findings.json criado com sucesso!")
