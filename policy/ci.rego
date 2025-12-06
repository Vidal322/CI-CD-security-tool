package ci

import rego.v1

default allow := false

allow if {
  count(blocking_findings) == 0
}

blocking_findings contains finding if {
  finding := input[_]
  finding.severity in {"HIGH", "CRITICAL", "ERROR"}
}

decision := {
  "allow": allow,
  "count": count(blocking_findings),
  "violations": blocking_findings
}