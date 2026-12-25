# Tests for the cloud logging path, against a mock provider so they need no tenant.
# Run from infra/landing-zone/logging: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-kestrel-flow-logs"
      principal_id = "00000000-0000-0000-0000-000000000501"
    }
  }
  mock_resource "azurerm_eventhub_namespace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.EventHub/namespaces/evhns-kestrel-security" }
  }
  mock_resource "azurerm_eventhub" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.EventHub/namespaces/evhns-kestrel-security/eventhubs/security-export" }
  }
  mock_resource "azurerm_log_analytics_workspace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security" }
  }
  mock_resource "azurerm_application_insights" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Insights/components/appi-kestrel" }
  }
  mock_resource "azurerm_monitor_private_link_scope" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Insights/privateLinkScopes/ampls-kestrel" }
  }
  mock_resource "azurerm_monitor_action_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Insights/actionGroups/ag-kestrel-break-glass" }
  }
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.Storage/storageAccounts/stkestrelflowlogsva" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_workspace_and_export_are_private_and_keyless" {
  command = plan

  assert {
    condition     = !azurerm_log_analytics_workspace.security.local_authentication_enabled && !azurerm_log_analytics_workspace.security.internet_ingestion_enabled && !azurerm_log_analytics_workspace.security.internet_query_enabled
    error_message = "The workspace takes no shared keys and no internet ingestion or queries."
  }
  assert {
    condition     = !azurerm_eventhub_namespace.export.public_network_access_enabled && !azurerm_eventhub_namespace.export.local_authentication_enabled
    error_message = "The Event Hub is reached only through its private endpoint, with Entra ID."
  }
  assert {
    condition     = azurerm_eventhub_namespace.export.sku == "Premium" && azurerm_eventhub_namespace_customer_managed_key.export.infrastructure_encryption_enabled && endswith(tolist(azurerm_eventhub_namespace_customer_managed_key.export.key_vault_key_ids)[0], "/keys/security-export")
    error_message = "The export is encrypted with its own customer-managed key and infrastructure encryption."
  }
}

run "entra_logs_reach_splunk" {
  command = plan

  assert {
    condition     = azurerm_monitor_aad_diagnostic_setting.entra.log_analytics_workspace_id == azurerm_log_analytics_workspace.security.id
    error_message = "Entra ID's logs must land in the security workspace."
  }
  assert {
    condition     = alltrue([for t in ["SigninLogs", "AuditLogs", "AADNonInteractiveUserSignInLogs", "AADServicePrincipalSignInLogs", "AADManagedIdentitySignInLogs"] : contains(azurerm_log_analytics_data_export_rule.splunk.table_names, t)])
    error_message = "Every Entra sign-in table and the audit table must be exported to Splunk."
  }
  # DE-1.8.5. Identity threat detection reads Entra ID Protection's risk records.
  assert {
    condition     = alltrue([for t in ["AADUserRiskEvents", "AADRiskyUsers", "AADServicePrincipalRiskEvents", "AADRiskyServicePrincipals"] : contains(azurerm_log_analytics_data_export_rule.splunk.table_names, t)])
    error_message = "Entra ID Protection's risk tables must be exported to Splunk."
  }
}

run "missing_risk_categories_are_refused" {
  command = plan
  variables {
    entra_log_categories = ["SignInLogs", "NonInteractiveUserSignInLogs", "ServicePrincipalSignInLogs", "ManagedIdentitySignInLogs", "AuditLogs"]
  }
  expect_failures = [var.entra_log_categories]
}

run "missing_sign_in_categories_are_refused" {
  command = plan
  variables {
    entra_log_categories = ["SignInLogs", "AuditLogs"]
  }
  expect_failures = [var.entra_log_categories]
}

run "the_flow_log_storage_meets_its_exemption" {
  command = plan

  assert {
    condition     = azurerm_storage_account.flow_logs.network_rules[0].default_action == "Deny" && tolist(azurerm_storage_account.flow_logs.network_rules[0].bypass) == tolist(["AzureServices"])
    error_message = "The account denies every network but trusted Azure services."
  }
  assert {
    condition     = length(azurerm_storage_account.flow_logs.network_rules[0].ip_rules) == 0 && length(azurerm_storage_account.flow_logs.network_rules[0].virtual_network_subnet_ids) == 0
    error_message = "No IP address or subnet is allowed."
  }
  assert {
    condition     = azurerm_storage_account.flow_logs.infrastructure_encryption_enabled && !azurerm_storage_account.flow_logs.shared_access_key_enabled && endswith(azurerm_storage_account.flow_logs.customer_managed_key[0].key_vault_key_id, "/keys/flow-logs")
    error_message = "The account keeps its customer-managed key, infrastructure encryption, and no shared keys."
  }
  assert {
    condition     = azurerm_storage_account.flow_logs.tags["policy-exemption"] == "CCB-2027-022" && tolist(azurerm_resource_policy_exemption.flow_logs.policy_definition_reference_ids) == tolist(["kestrel-storage-public-network-disabled"])
    error_message = "The exemption is tagged with its decision and relaxes only the one policy."
  }
}

run "the_workspace_is_reached_only_through_the_private_link" {
  command = plan

  assert {
    condition     = azurerm_monitor_private_link_scope.security.ingestion_access_mode == "PrivateOnly" && azurerm_monitor_private_link_scope.security.query_access_mode == "PrivateOnly"
    error_message = "The private link scope admits ingestion and queries only through private endpoints."
  }
  assert {
    condition     = tolist(azurerm_private_endpoint.monitor.private_service_connection[0].subresource_names) == tolist(["azuremonitor"]) && length(azurerm_private_endpoint.monitor.private_dns_zone_group[0].private_dns_zone_ids) == 6
    error_message = "The endpoint connects to the scope's azuremonitor subresource with all six zones."
  }
}

run "a_missing_monitor_zone_is_refused" {
  command = plan
  variables {
    monitor_private_dns_zone_ids = ["/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.monitor.azure.us"]
  }
  expect_failures = [var.monitor_private_dns_zone_ids]
}

run "every_cloud_break_glass_sign_in_alerts_directly" {
  command = plan

  assert {
    condition     = length(local.break_glass_upns) == 2 && alltrue([for u in local.break_glass_upns : strcontains(azurerm_monitor_scheduled_query_rules_alert_v2.break_glass.criteria[0].query, u)])
    error_message = "The direct alert must watch both cloud break-glass accounts."
  }
  assert {
    condition     = azurerm_monitor_scheduled_query_rules_alert_v2.break_glass.severity == 0 && azurerm_monitor_scheduled_query_rules_alert_v2.break_glass.criteria[0].threshold == 0 && azurerm_monitor_scheduled_query_rules_alert_v2.break_glass.evaluation_frequency == "PT5M"
    error_message = "Any break-glass sign-in must raise a critical alert within five minutes."
  }
  assert {
    condition     = length(azurerm_monitor_action_group.break_glass.email_receiver) == 2
    error_message = "The alert must reach the Security Team on-call and the CSSP."
  }
}

run "an_alert_missing_the_cssp_is_refused" {
  command = plan

  variables {
    break_glass_alert_recipients = { security-team-on-call = "kestrel-soc-oncall@parent.mil" }
  }

  expect_failures = [var.break_glass_alert_recipients]
}

run "the_export_namespace_firewall_denies_by_default" {
  command = plan

  assert {
    condition     = azurerm_eventhub_namespace.export.network_rulesets[0].default_action == "Deny" && !azurerm_eventhub_namespace.export.network_rulesets[0].trusted_service_access_enabled && length(azurerm_eventhub_namespace.export.network_rulesets[0].ip_rule) == 0
    error_message = "The export namespace's firewall denies every source, with no trusted service exception (NE-2.3.1)."
  }
}

run "application_performance_telemetry_is_private_and_keyless" {
  command = plan

  assert {
    condition     = azurerm_application_insights.apm.workspace_id == azurerm_log_analytics_workspace.security.id && !azurerm_application_insights.apm.local_authentication_enabled && !azurerm_application_insights.apm.internet_ingestion_enabled && !azurerm_application_insights.apm.internet_query_enabled
    error_message = "Application Insights sits on the security workspace and takes no shared keys and nothing from the internet."
  }
  assert {
    condition     = azurerm_monitor_private_link_scoped_service.apm.linked_resource_id == azurerm_application_insights.apm.id
    error_message = "Application Insights is reached through the private link scope."
  }
  assert {
    condition     = alltrue([for k, r in azurerm_role_assignment.apm_publisher : r.role_definition_name == "Monitoring Metrics Publisher" && r.scope == azurerm_application_insights.apm.id]) && length(azurerm_role_assignment.apm_publisher) == length(var.apm_publishers)
    error_message = "Each service publishes with its own identity, which holds only Monitoring Metrics Publisher on the resource."
  }
}
