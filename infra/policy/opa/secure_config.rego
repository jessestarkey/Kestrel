# The landing zone's guardrails, checked in the pipeline before Azure Policy sees them.
# DI-3.1.3 and DI-3.1.4. Azure Policy remains the enforcement point in the tenant.
package main

import rego.v1

required_tags := {"owner-team", "segment", "environment", "classification", "mission-criticality", "recovery-objective", "exposure", "end-of-support"}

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
		"azurerm_postgresql_flexible_server", "azurerm_eventhub_namespace",
	}

	# Azure defaults these services to public access, so a plan that omits the setting is public.
	object.get(after(r), "public_network_access_enabled", true) != false
	not exempt_storage(r)
	msg := sprintf("%s: public network access must be disabled", [r.address])
}

# The one exemption: a storage account tagged with its board decision, whose network
# rules deny everything except trusted Azure services (infra/policy/exemptions.yaml).
exempt_storage(r) if {
	r.type == "azurerm_storage_account"
	regex.match(`^CCB-[0-9]{4}-[0-9]{3}$`, object.get(object.get(after(r), "tags", {}), "policy-exemption", ""))
	rules := after(r).network_rules[0]
	rules.default_action == "Deny"
	rules.bypass == ["AzureServices"]
	count(object.get(rules, "ip_rules", [])) == 0
	count(object.get(rules, "virtual_network_subnet_ids", [])) == 0
}

# Each service's own firewall denies by default, as a second layer behind private access.
# Azure opens these firewalls when the block is omitted, so an omitted block is refused.
# NE-2.3.1.
firewall_blocks := {
	"azurerm_storage_account": "network_rules",
	"azurerm_key_vault": "network_acls",
	"azurerm_eventhub_namespace": "network_rulesets",
}

deny contains msg if {
	some r in changed
	block := firewall_blocks[r.type]
	not default_deny(object.get(after(r), block, []))
	msg := sprintf("%s: the service firewall must deny by default", [r.address])
}

default_deny(rules) if {
	count(rules) == 1
	rules[0].default_action == "Deny"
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
