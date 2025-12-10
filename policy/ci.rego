package ci

import rego.v1
import future.time

########################################
# Core blocking logic
########################################

default allow := false

# Findings that still block the pipeline (after Python has already
# applied waivers/suppressions/downgrades to findings.json).
blocking_findings contains finding if {
  finding := input[_]
  finding.severity in {"HIGH", "CRITICAL", "ERROR"}
}

########################################
# Waiver data from waivers.yaml
########################################

# Safe default if waivers.yaml isn’t present or has no waivers.
waiver_list := data.waivers.waivers if {
  data.waivers.waivers
} else := [] if {
  not data.waivers.waivers
}

waiver_defaults := data.waivers.defaults if {
  data.waivers.defaults
} else := {"action": "suppress"} if {
  not data.waivers.defaults
}

allowed_actions := {"suppress", "downgrade"}
allowed_severities := {
  "LOW",
  "MEDIUM",
  "HIGH",
  "CRITICAL",
  "ERROR",
  "WARNING",
}
allowed_match_keys := {
  "tool",
  "rule",
  "file",
  "target",
  "severity",
  "cwe",
  "package_name",
  "vulnerability_id",
}

########################################
# Helper: object has field?
########################################

has_field(obj, key) if {
  _ := obj[key]
}

########################################
# Waiver errors (per waiver.id)
########################################
# waiver_errors[w_id][e] = each error map for that waiver
########################################

# 1) id must exist and be non-empty
waiver_errors[w.id] contains {"code": "missing_id"} if {
  w := waiver_list[_]
  not has_field(w, "id")
}
waiver_errors[w.id] contains {"code": "missing_id"} if {
  w := waiver_list[_]
  has_field(w, "id")
  w.id == ""
}

# 2) description must exist and be non-empty
waiver_errors[w.id] contains {"code": "missing_description"} if {
  w := waiver_list[_]
  not has_field(w, "description")
}
waiver_errors[w.id] contains {"code": "missing_description"} if {
  w := waiver_list[_]
  has_field(w, "description")
  w.description == ""
}

# 3) action must be valid (considering defaults)
waiver_errors[w.id] contains {
  "code": "invalid_action",
  "value": action,
} if {
  w := waiver_list[_]
  action := waiver_action(w)
  not action in allowed_actions
}

# 4) match must exist and be non-empty
waiver_errors[w.id] contains {"code": "missing_match"} if {
  w := waiver_list[_]
  not has_field(w, "match")
}
waiver_errors[w.id] contains {"code": "missing_match"} if {
  w := waiver_list[_]
  has_field(w, "match")
  m := w.match
  # No keys inside match
  not some k
  has_field(m, k)
}

# 5) match must not contain unknown keys
waiver_errors[w.id] contains {
  "code": "invalid_match_keys",
  "keys": bad,
} if {
  w := waiver_list[_]
  has_field(w, "match")
  m := w.match
  keys := {k | has_field(m, k)}
  bad := {k | k := keys[_]; not k in allowed_match_keys}
  count(bad) > 0
}

# 6) expires_at must exist
waiver_errors[w.id] contains {"code": "missing_expires_at"} if {
  w := waiver_list[_]
  not has_field(w, "expires_at")
}

# 7) expires_at must not be in the past
waiver_errors[w.id] contains {
  "code": "expired_waiver",
  "expires_at": w.expires_at,
} if {
  w := waiver_list[_]
  has_field(w, "expires_at")
  exp := future_time.parse_rfc3339_ns(w.expires_at)
  now := future_time.now_ns()
  now > exp
}

# 8) target_severity must be valid and present if action == downgrade
waiver_errors[w.id] contains {
  "code": "invalid_target_severity",
  "value": w.target_severity,
} if {
  w := waiver_list[_]
  waiver_action(w) == "downgrade"
  (
    not has_field(w, "target_severity") or
    (has_field(w, "target_severity") and not w.target_severity in allowed_severities)
  )
}

# 9) If action == suppress, target_severity MUST NOT be set
waiver_errors[w.id] contains {
  "code": "suppress_with_target_severity",
  "action": waiver_action(w),
  "target_severity": w.target_severity,
} if {
  w := waiver_list[_]
  waiver_action(w) == "suppress"
  has_field(w, "target_severity")
}

########################################
# Helper: effective waiver action
########################################

waiver_action(w) := action if {
  has_field(w, "action")
  action := w.action
} else := action if {
  not has_field(w, "action")
  action := waiver_defaults.action
}

########################################
# Aggregated waiver validation results
########################################

# List of invalid waivers with their errors
invalid_waivers := [res |
  w := waiver_list[_]
  errs := {e | waiver_errors[w.id][e]}
  count(errs) > 0
  res := {
    "id": w.id,
    "description": w.description,
    "errors": errs,
  }
]

waivers_invalid if {
  some _ in invalid_waivers
}

########################################
# Final allow + decision
########################################

# Pipeline passes only if:
#  - no blocking findings remain (after Python’s waivers applied)
#  - no invalid waivers are present in waivers.yaml
allow if {
  count(blocking_findings) == 0
  not waivers_invalid
}

decision := {
  "allow": allow,
  "count": count(blocking_findings),
  "violations": blocking_findings,
  "waivers": {
    "total": count(waiver_list),
    "invalid": invalid_waivers,
  },
}
