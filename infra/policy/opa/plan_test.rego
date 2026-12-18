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
	"classification": "CUI", "mission-criticality": "mission-critical", "recovery-objective": "4h",
	"exposure": "internal",
	"end-of-support": "service-managed",
}

storage_firewall := [{"default_action": "Deny", "bypass": ["None"]}]

vault_firewall := [{"default_action": "Deny", "bypass": "None"}]

test_public_ip_denied if {
	count(deny) > 0 with input as plan("azurerm_public_ip", {})
}

test_private_storage_allowed if {
	count(deny) == 0 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": false, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_public_storage_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": true, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_plain_http_storage_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": false, "min_tls_version": "TLS1_2", "https_traffic_only_enabled": false, "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_old_storage_tls_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": false, "min_tls_version": "TLS1_0", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_vault_needs_purge_protection if {
	count(deny) == 1 with input as plan("azurerm_key_vault", {"network_acls": vault_firewall, "public_network_access_enabled": false, "purge_protection_enabled": false})
}

test_vault_compliant if {
	count(deny) == 0 with input as plan("azurerm_key_vault", {"network_acls": vault_firewall, "public_network_access_enabled": false, "purge_protection_enabled": true})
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

test_untagged_network_denied if {
	count(deny) == 1 with input as plan("azurerm_virtual_network", {"tags": null})
}

test_misspelled_owner_denied if {
	count(deny) == 1 with input as plan("azurerm_resource_group", {"tags": object.union(good_tags, {"owner-team": "Platfrom"})})
}

test_unknown_environment_denied if {
	count(deny) == 1 with input as plan("azurerm_resource_group", {"tags": object.union(good_tags, {"environment": "staging"})})
}

test_wrong_payload_vendor_denied if {
	count(deny) == 1 with input as plan("azurerm_resource_group", {"tags": object.union(good_tags, {"payload-vendor": "Payload Vendor C"})})
}

test_undated_end_of_support_denied if {
	count(deny) == 1 with input as plan("azurerm_resource_group", {"tags": object.union(good_tags, {"end-of-support": "soon"})})
}

test_dated_end_of_support_allowed if {
	count(deny) == 0 with input as plan("azurerm_resource_group", {"tags": object.union(good_tags, {"end-of-support": "2031-10-14", "payload-vendor": "Payload Vendor A"})})
}

test_sql_tls_denied if {
	count(deny) == 1 with input as plan("azurerm_mssql_server", {"minimum_tls_version": "1.1", "public_network_access_enabled": false, "transparent_data_encryption_key_vault_key_id": "k"})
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
	count(deny) == 1 with input as plan("azurerm_mssql_server", {"public_network_access_enabled": true, "minimum_tls_version": "1.2", "transparent_data_encryption_key_vault_key_id": "k"})
}

test_public_ai_account_denied if {
	count(deny) == 1 with input as plan("azurerm_cognitive_account", {"public_network_access_enabled": true, "local_auth_enabled": false})
}

test_private_registry_allowed if {
	count(deny) == 0 with input as plan("azurerm_container_registry", {"public_network_access_enabled": false})
}

test_public_search_denied if {
	count(deny) == 1 with input as plan("azurerm_search_service", {"public_network_access_enabled": true, "local_authentication_enabled": false})
}

test_omitted_public_access_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

good_vm := {"encryption_at_host_enabled": true, "os_disk": [{"disk_encryption_set_id": "des"}]}

test_encrypted_vm_allowed if {
	count(deny) == 0 with input as plan("azurerm_linux_virtual_machine", good_vm)
}

test_vm_without_host_encryption_denied if {
	count(deny) == 1 with input as plan("azurerm_windows_virtual_machine", object.union(good_vm, {"encryption_at_host_enabled": false}))
}

test_vm_on_platform_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_linux_virtual_machine", object.union(good_vm, {"os_disk": [{"disk_encryption_set_id": null}]}))
}

test_cluster_without_disk_key_denied if {
	count(deny) == 1 with input as plan("azurerm_kubernetes_cluster", {"default_node_pool": [{"host_encryption_enabled": true}]})
}

test_node_pool_without_host_encryption_denied if {
	count(deny) == 1 with input as plan("azurerm_kubernetes_cluster_node_pool", {"host_encryption_enabled": false})
}

test_storage_on_platform_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": false, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true})
}

test_storage_without_infrastructure_encryption_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": storage_firewall, "public_network_access_enabled": false, "min_tls_version": "TLS1_2", "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_sql_on_platform_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_mssql_server", {"public_network_access_enabled": false, "minimum_tls_version": "1.2"})
}

flow_log_storage := {
	"public_network_access_enabled": true, "min_tls_version": "TLS1_2",
	"infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}],
	"tags": object.union(good_tags, {"policy-exemption": "CCB-2027-022"}),
	"network_rules": [{"default_action": "Deny", "bypass": ["AzureServices"], "ip_rules": [], "virtual_network_subnet_ids": []}],
}

test_exempt_flow_log_storage_allowed if {
	count(deny) == 0 with input as plan("azurerm_storage_account", flow_log_storage)
}

test_exempt_storage_with_an_ip_rule_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", object.union(object.remove(flow_log_storage, ["network_rules"]), {"network_rules": [{"default_action": "Deny", "bypass": ["AzureServices"], "ip_rules": ["203.0.113.5"], "virtual_network_subnet_ids": []}]}))
}

test_public_storage_without_its_decision_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", object.union(object.remove(flow_log_storage, ["tags"]), {"tags": good_tags}))
}

good_postgres := {"public_network_access_enabled": false, "customer_managed_key": [{"key_vault_key_id": "k"}]}

test_private_postgres_on_its_key_allowed if {
	count(deny) == 0 with input as plan("azurerm_postgresql_flexible_server", good_postgres)
}

test_public_postgres_denied if {
	count(deny) == 1 with input as plan("azurerm_postgresql_flexible_server", object.union(good_postgres, {"public_network_access_enabled": true}))
}

test_postgres_on_platform_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_postgresql_flexible_server", {"public_network_access_enabled": false})
}

test_postgres_tls_1_1_denied if {
	count(deny) == 1 with input as plan("azurerm_postgresql_flexible_server_configuration", {"name": "ssl_min_protocol_version", "value": "TLSv1.1"})
}

test_postgres_plaintext_denied if {
	count(deny) == 1 with input as plan("azurerm_postgresql_flexible_server_configuration", {"name": "require_secure_transport", "value": "off"})
}

test_postgres_tls_settings_allowed if {
	count(deny) == 0 with input as {"resource_changes": [
		{"address": "a", "type": "azurerm_postgresql_flexible_server_configuration", "change": {"actions": ["create"], "after": {"name": "ssl_min_protocol_version", "value": "TLSv1.2"}}},
		{"address": "b", "type": "azurerm_postgresql_flexible_server_configuration", "change": {"actions": ["create"], "after": {"name": "require_secure_transport", "value": "ON"}}},
	]}
}

test_storage_without_its_firewall_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"public_network_access_enabled": false, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_storage_firewall_allowing_by_default_denied if {
	count(deny) == 1 with input as plan("azurerm_storage_account", {"network_rules": [{"default_action": "Allow"}], "public_network_access_enabled": false, "min_tls_version": "TLS1_2", "infrastructure_encryption_enabled": true, "customer_managed_key": [{"key_vault_key_id": "k"}]})
}

test_vault_without_its_firewall_denied if {
	count(deny) == 1 with input as plan("azurerm_key_vault", {"public_network_access_enabled": false, "purge_protection_enabled": true})
}

good_namespace := {"public_network_access_enabled": false, "local_authentication_enabled": false, "network_rulesets": [{"default_action": "Deny", "trusted_service_access_enabled": false}]}

test_private_namespace_allowed if {
	count(deny) == 0 with input as plan("azurerm_eventhub_namespace", good_namespace)
}

test_public_namespace_denied if {
	count(deny) == 1 with input as plan("azurerm_eventhub_namespace", object.union(good_namespace, {"public_network_access_enabled": true}))
}

test_namespace_firewall_allowing_by_default_denied if {
	count(deny) == 1 with input as plan("azurerm_eventhub_namespace", object.union(good_namespace, {"network_rulesets": [{"default_action": "Allow"}]}))
}

# Platform service baselines, DI-3.4.1.
good_function_app := {"public_network_access_enabled": false, "https_only": true, "site_config": [{"ftps_state": "Disabled", "remote_debugging_enabled": false}]}

test_baselined_function_app_allowed if {
	count(deny) == 0 with input as plan("azurerm_linux_function_app", good_function_app)
}

test_function_app_with_ftps_denied if {
	count(deny) == 1 with input as plan("azurerm_linux_function_app", object.union(good_function_app, {"site_config": [{"ftps_state": "FtpsOnly"}]}))
}

test_function_app_over_http_denied if {
	count(deny) == 1 with input as plan("azurerm_windows_function_app", object.union(good_function_app, {"https_only": false}))
}

test_web_app_with_remote_debugging_denied if {
	count(deny) == 1 with input as plan("azurerm_linux_web_app", object.union(good_function_app, {"site_config": [{"remote_debugging_enabled": true}]}))
}

test_public_function_app_denied if {
	count(deny) == 1 with input as plan("azurerm_linux_function_app", object.union(good_function_app, {"public_network_access_enabled": true}))
}

test_private_queue_without_keys_allowed if {
	count(deny) == 0 with input as plan("azurerm_servicebus_namespace", {"public_network_access_enabled": false, "local_auth_enabled": false})
}

test_queue_with_shared_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_servicebus_namespace", {"public_network_access_enabled": false})
}

test_event_hub_with_shared_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_eventhub_namespace", object.union(good_namespace, {"local_authentication_enabled": true}))
}

test_search_with_api_keys_denied if {
	count(deny) == 1 with input as plan("azurerm_search_service", {"public_network_access_enabled": false})
}

test_registry_admin_account_denied if {
	count(deny) == 1 with input as plan("azurerm_container_registry", {"public_network_access_enabled": false, "admin_enabled": true})
}

test_public_ml_workspace_denied if {
	count(deny) == 1 with input as plan("azurerm_machine_learning_workspace", {"public_network_access_enabled": true})
}
