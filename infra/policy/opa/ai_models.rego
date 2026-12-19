# Hosted model versions. AI-1.5.1, under infra/pipeline/model-integrity.yaml.
#
# Each Azure OpenAI deployment serves only the model version KESTREL approved for it, and
# never upgrades on the provider's schedule. check_model_integrity.py holds this list to
# the register's hosted_models, so the two cannot drift apart. A new version reaches this
# list only after AISP Section 3's re-test and a register change.
package main

import rego.v1

approved_hosted_models := {
	{"format": "OpenAI", "name": "gpt-4o", "version": "2024-11-20"},
	{"format": "OpenAI", "name": "text-embedding-ada-002", "version": "2"},
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_cognitive_deployment"
	some m in object.get(after(r), "model", [])
	not {"format": object.get(m, "format", ""), "name": object.get(m, "name", ""), "version": object.get(m, "version", "")} in approved_hosted_models
	msg := sprintf("AIM-01 %s: model %s version %s is not an approved hosted model version", [r.address, object.get(m, "name", ""), object.get(m, "version", "unset")])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_cognitive_deployment"
	object.get(after(r), "version_upgrade_option", "OnceNewDefaultVersionAvailable") != "NoAutoUpgrade"
	msg := sprintf("AIM-02 %s: version_upgrade_option must be NoAutoUpgrade, so the provider cannot change the model", [r.address])
}
