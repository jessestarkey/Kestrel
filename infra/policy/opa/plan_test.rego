# Tests for the plan checks. Each builds a minimal plan and checks what is denied.
package main

import rego.v1

plan(type, values) := {"resource_changes": [{
	"address": sprintf("%s.test", [type]),
	"type": type,
	"change": {"actions": ["create"], "after": values},
}]}

good_tags := {
	"owner-team": "Platform", "segment": "Platform Prod", "environment": "prod",
	"classification": "CUI", "criticality": "tier1", "end-of-support": "service-managed",
}

test_public_ip_denied if {
	count(deny) > 0 with input as plan("azurerm_public_ip", {})
}

test_private_storage_allowed if {
	count(deny) == 0 with input as plan("azurerm_storage_account", {"public_network_access_enabled": false, "min_tls_version": "TLS1_2"})
}

test_public_storage_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"public_network_access_enabled": true, "min_tls_version": "TLS1_2"})
}

test_old_storage_tls_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"public_network_access_enabled": false, "min_tls_version": "TLS1_0"})
}

test_vault_needs_purge_protection if {
	count(deny) == 1 with input as plan("azurerm_key_vault", {"public_network_access_enabled": false, "purge_protection_enabled": false})
}

test_vault_compliant if {
	count(deny) == 0 with input as plan("azurerm_key_vault", {"public_network_access_enabled": false, "purge_protection_enabled": true})
}

test_ai_key_auth_denied if {
	count(deny) == 1 with input as plan("azurerm_cognitive_account", {"local_auth_enabled": true, "public_network_access_enabled": false})
}

test_untagged_group_denied if {
	count(deny) == 1 with input as plan("azurerm_resource_group", {"tags": {"owner-team": "ML"}})
}

test_tagged_group_allowed if {
	count(deny) == 0 with input as plan("azurerm_resource_group", {"tags": good_tags})
}

test_sql_tls_denied if {
	count(deny) == 1 with input as plan("azurerm_mssql_server", {"minimum_tls_version": "1.1", "public_network_access_enabled": false})
}

test_small_rsa_denied if {
	count(deny) == 1 with input as plan("azurerm_key_vault_key", {"key_type": "RSA-HSM", "key_size": 2048})
}

test_rsa_3072_allowed if {
	count(deny) == 0 with input as plan("azurerm_key_vault_key", {"key_type": "RSA-HSM", "key_size": 3072})
}

test_p256_denied if {
	count(deny) == 1 with input as plan("azurerm_key_vault_key", {"key_type": "EC-HSM", "curve": "P-256"})
}

test_p384_allowed if {
	count(deny) == 0 with input as plan("azurerm_key_vault_key", {"key_type": "EC-HSM", "curve": "P-384"})
}

test_deletes_ignored if {
	count(deny) == 0 with input as {"resource_changes": [{"address": "azurerm_public_ip.old", "type": "azurerm_public_ip", "change": {"actions": ["delete"], "after": null}}]}
}

test_public_sql_denied if {
	count(deny) == 1 with input as plan("azurerm_mssql_server", {"public_network_access_enabled": true, "minimum_tls_version": "1.2"})
}

test_public_ai_account_denied if {
	count(deny) == 1 with input as plan("azurerm_cognitive_account", {"public_network_access_enabled": true, "local_auth_enabled": false})
}

test_private_registry_allowed if {
	count(deny) == 0 with input as plan("azurerm_container_registry", {"public_network_access_enabled": false})
}

test_public_search_denied if {
	count(deny) == 1 with input as plan("azurerm_search_service", {"public_network_access_enabled": true})
}

test_omitted_public_access_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"min_tls_version": "TLS1_2"})
}
