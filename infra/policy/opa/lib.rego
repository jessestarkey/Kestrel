# Shared helpers for KESTREL's plan checks. Conftest runs these against the JSON that
# `tofu show -json` writes for a plan, so a change is stopped before it applies.
package main

import rego.v1

# Resources the plan creates or changes, with their planned values.
changed contains r if {
	some r in input.resource_changes
	some action in r.change.actions
	action in {"create", "update"}
}

after(r) := r.change.after
