# Tests for the hosted model version rules, from the plan helpers in plan_test.rego.
package main

import rego.v1

ai_denies(prefix, values) := {m | some m in deny with input as plan("azurerm_cognitive_deployment", values); startswith(m, prefix)}

good_deployment := {
	"model": [{"format": "OpenAI", "name": "gpt-4o", "version": "2024-11-20"}],
	"version_upgrade_option": "NoAutoUpgrade",
}

test_approved_deployment_allowed if {
	count(deny) == 0 with input as plan("azurerm_cognitive_deployment", good_deployment)
}

test_unapproved_version_denied if {
	count(ai_denies("AIM-01", object.union(good_deployment, {"model": [{"format": "OpenAI", "name": "gpt-4o", "version": "2024-08-06"}]}))) == 1
}

test_unset_version_denied if {
	count(ai_denies("AIM-01", object.union(good_deployment, {"model": [{"format": "OpenAI", "name": "gpt-4o"}]}))) == 1
}

test_other_model_denied if {
	count(ai_denies("AIM-01", object.union(good_deployment, {"model": [{"format": "OpenAI", "name": "gpt-4.1", "version": "2025-04-14"}]}))) == 1
}

test_default_upgrade_option_denied if {
	count(ai_denies("AIM-02", object.remove(good_deployment, ["version_upgrade_option"]))) == 1
}

test_auto_upgrade_denied if {
	count(ai_denies("AIM-02", object.union(good_deployment, {"version_upgrade_option": "OnceCurrentVersionExpired"}))) == 1
}
