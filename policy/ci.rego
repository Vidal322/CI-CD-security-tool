package ci

default allow = false

allow {
  count(high_severity_findings) == 0
}

high_severity_findings[finding] {
  finding := input[_]
  finding.severity == "HIGH"
}

decision = {
  "allow": allow,
  "high_severity_count": count(high_severity_findings),
  "findings": high_severity_findings
}