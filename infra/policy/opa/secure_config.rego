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
		"azurerm_postgresql_flexible_server", "azurerm_servicebus_namespace", "azurerm_eventhub_namespace",
		"azurerm_machine_learning_workspace", "azurerm_linux_function_app", "azurerm_windows_function_app",
		"azurerm_linux_web_app", "azurerm_windows_web_app",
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

# Tagging enforcement, DI-1.3.3. Every resource whose plan carries a tags attribute can
# be tagged, so it must carry every required tag, each with a value the tagging framework
# allows. infra/inventory/check_tagging.py holds these sets to tagging.yaml, and the
# allowed tag values definition holds Azure Policy to the same values.
allowed_tag_values := {
	"owner-team": {"Platform", "ML", "Data", "Mission Team 1", "Mission Team 2", "Security", "Identity", "Network", "IT Operations", "Fleet Operations", "Program Office"},
	"segment": {"Cloud hub", "DMZ", "VDI", "Platform Dev/Test", "Platform Prod", "ML Dev/Test", "ML Prod", "Mission Team 1 Dev/Test", "Mission Team 1 Prod", "Mission Team 2 Dev/Test", "Mission Team 2 Prod", "Recovery keys"},
	"environment": {"prod", "devtest"},
	"classification": {"CUI"},
	"mission-criticality": {"mission-critical", "mission-essential", "mission-support", "administrative"},
	"recovery-objective": {"4h", "24h", "7d"},
	"exposure": {"public", "internal"},
	"payload-vendor": {"Payload Vendor A", "Payload Vendor B"},
}

taggable(r) if "tags" in object.keys(after(r))

deny contains msg if {
	some r in changed
	taggable(r)
	missing := required_tags - {k | some k, _ in object.get(after(r), "tags", {})}
	count(missing) > 0
	msg := sprintf("%s: missing required tags %v", [r.address, sort(missing)])
}

deny contains msg if {
	some r in changed
	taggable(r)
	some k, v in object.get(after(r), "tags", {})
	allowed := allowed_tag_values[k]
	not v in allowed
	msg := sprintf("%s: tag %s has the value %q, which the tagging framework does not allow", [r.address, k, v])
}

deny contains msg if {
	some r in changed
	taggable(r)
	v := object.get(after(r), "tags", {})["end-of-support"]
	v != "service-managed"
	not regex.match(`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`, v)
	msg := sprintf("%s: end-of-support must be a date or service-managed, not %q", [r.address, v])
}

# Platform service baselines, DI-3.4.1. Each mirrors a definition in the IL5 secure
# configuration initiative, as infra/policy/azure/platform-baselines.yaml lists them.
local_auth_setting := {
	"azurerm_search_service": "local_authentication_enabled",
	"azurerm_eventhub_namespace": "local_authentication_enabled",
	"azurerm_servicebus_namespace": "local_auth_enabled",
}

deny contains msg if {
	some r in changed
	field := local_auth_setting[r.type]
	object.get(after(r), field, true) != false
	msg := sprintf("%s: key authentication must be disabled", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_container_registry"
	some field in ["admin_enabled", "anonymous_pull_enabled"]
	object.get(after(r), field, false) != false
	msg := sprintf("%s: %s must be off", [r.address, field])
}

web_apps := {"azurerm_linux_function_app", "azurerm_windows_function_app", "azurerm_linux_web_app", "azurerm_windows_web_app"}

deny contains msg if {
	some r in changed
	r.type in web_apps
	object.get(after(r), "https_only", false) != true
	msg := sprintf("%s: must accept HTTPS only", [r.address])
}

deny contains msg if {
	some r in changed
	r.type in web_apps
	site := object.get(after(r), "site_config", [{}])[0]
	object.get(site, "ftps_state", "Disabled") != "Disabled"
	msg := sprintf("%s: FTP and FTPS must be disabled, since code deploys through the pipeline", [r.address])
}

deny contains msg if {
	some r in changed
	r.type in web_apps
	site := object.get(after(r), "site_config", [{}])[0]
	object.get(site, "remote_debugging_enabled", false) != false
	msg := sprintf("%s: remote debugging must be off", [r.address])
}
