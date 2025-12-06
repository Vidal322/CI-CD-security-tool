package ci

default allow := false

allow if {
  count(high_severity_findings) == 0
}

high_severity_findings contains finding if {
  finding := input[_]
  finding.severity in {"HIGH", "CRITICAL"}
}

decision := {
  "allow": allow,
  "high_severity_count": count(high_severity_findings),
  "findings": high_severity_findings
}