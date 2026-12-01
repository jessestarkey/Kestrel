# The landing zone's guardrails, checked in the pipeline before Azure Policy sees them.
# DI-3.1.3 and DI-3.1.4. Azure Policy remains the enforcement point in the tenant.
package main

import rego.v1

required_tags := {"owner-team", "segment", "environment", "classification", "criticality", "end-of-support"}

deny contains msg if {
	some r in changed
	r.type == "azurerm_public_ip"
	msg := sprintf("%s: public IP addresses are not allowed in any spoke", [r.address])
}

deny contains msg if {
	some r in changed
	r.type in {
		"azurerm_storage_account", "azurerm_key_vault", "azurerm_mssql_server",
		"azurerm_cognitive_account", "azurerm_container_registry", "azurerm_search_service",
	}

	# Azure defaults these services to public access, so a plan that omits the setting is public.
	object.get(after(r), "public_network_access_enabled", true) != false
	msg := sprintf("%s: public network access must be disabled", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_key_vault"
	after(r).purge_protection_enabled != true
	msg := sprintf("%s: purge protection must be enabled", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_cognitive_account"
	after(r).local_auth_enabled != false
	msg := sprintf("%s: key authentication must be disabled", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_resource_group"
	missing := required_tags - {k | some k, _ in object.get(after(r), "tags", {})}
	count(missing) > 0
	msg := sprintf("%s: missing required tags %v", [r.address, sort(missing)])
}
