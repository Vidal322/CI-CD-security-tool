package ci

import rego.v1


default allow := false

# Findings that still block the pipeline
blocking_findings contains finding if {
  some i
  finding := input[i]
  finding.severity in {"HIGH", "CRITICAL", "ERROR"}
}

# Pipeline passes only if:
#  - no blocking findings in findings.json
allow if {
  count(blocking_findings) == 0
}

decision := {
  "allow": allow,
  "count": count(blocking_findings),
  "violations": blocking_findings,
}
