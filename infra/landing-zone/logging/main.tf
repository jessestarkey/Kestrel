# KESTREL's cloud logging path, in Platform Prod. DE-2.7.1 and DE-3.1.2.
#
# Every diagnostic setting, the tenant's logs, and traffic analytics land in the security
# workspace. The workspace exports them to an Event Hub, which the Splunk heavy forwarders
# pull over a private endpoint and the circuits. Nothing here is reachable from the
# internet, and nothing signs in with a shared key.
#
# VNet flow logs need a storage account in each spoke's region. Network Watcher writes to
# it only as a trusted Azure service, which public access Disabled would block, so the
# flow log storage account carries the one policy exemption decision CCB-2027-022
# approved. It still denies every network but trusted services, and it still takes a
# customer-managed key and infrastructure encryption.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

resource "azurerm_resource_group" "logging" {
  name     = "rg-plat-prod-logging"
  location = var.location
  tags     = var.tags
}

resource "azurerm_log_analytics_workspace" "security" {
  name                         = "law-kestrel-security"
  location                     = var.location
  resource_group_name          = azurerm_resource_group.logging.name
  sku                          = "PerGB2018"
  retention_in_days            = 90
  local_authentication_enabled = false
  internet_ingestion_enabled   = false
  internet_query_enabled       = false
  tags                         = var.tags
}

# Premium, because Event Hubs takes a customer-managed key only on Premium or Dedicated,
# and the export holds security logs for up to seven days.
resource "azurerm_eventhub_namespace" "export" {
  name                          = "evhns-kestrel-security"
  location                      = var.location
  resource_group_name           = azurerm_resource_group.logging.name
  sku                           = "Premium"
  capacity                      = 2
  public_network_access_enabled = false
  local_authentication_enabled  = false
  minimum_tls_version           = "1.2"
  tags                          = var.tags

  # The namespace's own firewall denies everything, with no trusted service exception and
  # no IP or network rules, so only its private endpoint connects. NE-2.3.1.
  network_rulesets = [{
    default_action                 = "Deny"
    public_network_access_enabled  = false
    trusted_service_access_enabled = false
    ip_rule                        = []
    virtual_network_rule           = []
  }]

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.export.id]
  }
}

# The namespace's identity, which may use only the export key.
resource "azurerm_user_assigned_identity" "export" {
  name                = "id-kestrel-security-export"
  location            = var.location
  resource_group_name = azurerm_resource_group.logging.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "export_key" {
  scope                = "${var.key_vault_id}/keys/security-export"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.export.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_eventhub_namespace_customer_managed_key" "export" {
  eventhub_namespace_id             = azurerm_eventhub_namespace.export.id
  key_vault_key_ids                 = ["${trimsuffix(var.key_vault_uri, "/")}/keys/security-export"]
  user_assigned_identity_id         = azurerm_user_assigned_identity.export.id
  infrastructure_encryption_enabled = true
  depends_on                        = [azurerm_role_assignment.export_key]
}

resource "azurerm_eventhub" "export" {
  name              = "security-export"
  namespace_id      = azurerm_eventhub_namespace.export.id
  partition_count   = 8
  message_retention = 7
}

# Entra ID's sign-in, audit, and provisioning logs. The tenant-wide setting sends them to
# the security workspace, which exports their tables to Splunk with everything else.
resource "azurerm_monitor_aad_diagnostic_setting" "entra" {
  name                       = "entra-to-security-workspace"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.security.id

  dynamic "enabled_log" {
    for_each = var.entra_log_categories
    content {
      category = enabled_log.value
    }
  }
}

# The tables the workspace sends to Splunk. Each is a table Microsoft supports for export.
resource "azurerm_log_analytics_data_export_rule" "splunk" {
  name                    = "to-splunk"
  resource_group_name     = azurerm_resource_group.logging.name
  workspace_resource_id   = azurerm_log_analytics_workspace.security.id
  destination_resource_id = azurerm_eventhub.export.id
  table_names             = var.exported_tables
  enabled                 = true
}

resource "azurerm_private_endpoint" "export" {
  name                = "pe-evhns-kestrel-security"
  location            = var.location
  resource_group_name = azurerm_resource_group.logging.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "evhns-kestrel-security"
    private_connection_resource_id = azurerm_eventhub_namespace.export.id
    subresource_names              = ["namespace"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "servicebus"
    private_dns_zone_ids = [var.servicebus_private_dns_zone_id]
  }
}

# One private link scope for the whole network, as Microsoft advises where peered networks
# share one DNS. Private-only modes keep ingestion and queries off the public endpoints.
# Diagnostic settings do not use this path, since Azure delivers them on its own channel.
resource "azurerm_monitor_private_link_scope" "security" {
  name                  = "ampls-kestrel"
  resource_group_name   = azurerm_resource_group.logging.name
  ingestion_access_mode = "PrivateOnly"
  query_access_mode     = "PrivateOnly"
  tags                  = var.tags
}

resource "azurerm_monitor_private_link_scoped_service" "security" {
  name                = "ampls-kestrel-law"
  resource_group_name = azurerm_resource_group.logging.name
  scope_name          = azurerm_monitor_private_link_scope.security.name
  linked_resource_id  = azurerm_log_analytics_workspace.security.id
}

resource "azurerm_private_endpoint" "monitor" {
  name                = "pe-ampls-kestrel"
  location            = var.location
  resource_group_name = azurerm_resource_group.logging.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "ampls-kestrel"
    private_connection_resource_id = azurerm_monitor_private_link_scope.security.id
    subresource_names              = ["azuremonitor"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "azuremonitor"
    private_dns_zone_ids = var.monitor_private_dns_zone_ids
  }
}

# Application performance telemetry. DE-2.4.6, under infra/logging/coverage.yaml apm.
# Workspace-based, so its records sit in the security workspace beside the logs Splunk
# already reads, and kept off the internet and shared keys like the workspace. Each
# service sends with its own Entra ID identity, which holds only Monitoring Metrics
# Publisher. The data center's services reach it through the same private link scope.
resource "azurerm_application_insights" "apm" {
  name                         = "appi-kestrel"
  location                     = var.location
  resource_group_name          = azurerm_resource_group.logging.name
  workspace_id                 = azurerm_log_analytics_workspace.security.id
  application_type             = "other"
  retention_in_days            = 90
  local_authentication_enabled = false
  internet_ingestion_enabled   = false
  internet_query_enabled       = false
  tags                         = var.tags
}

resource "azurerm_monitor_private_link_scoped_service" "apm" {
  name                = "ampls-kestrel-appi"
  resource_group_name = azurerm_resource_group.logging.name
  scope_name          = azurerm_monitor_private_link_scope.security.name
  linked_resource_id  = azurerm_application_insights.apm.id
}

resource "azurerm_role_assignment" "apm_publisher" {
  for_each             = var.apm_publishers
  scope                = azurerm_application_insights.apm.id
  role_definition_name = "Monitoring Metrics Publisher"
  principal_id         = each.value
}

# The flow log storage account's identity, which may use only the flow log key.
resource "azurerm_user_assigned_identity" "flow_logs" {
  name                = "id-kestrel-flow-logs"
  location            = var.location
  resource_group_name = azurerm_resource_group.logging.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "flow_log_key" {
  scope                = "${var.key_vault_id}/keys/flow-logs"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.flow_logs.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_storage_account" "flow_logs" {
  name                              = "stkestrelflowlogsva"
  location                          = var.location
  resource_group_name               = azurerm_resource_group.logging.name
  account_tier                      = "Standard"
  account_replication_type          = "LRS"
  min_tls_version                   = "TLS1_2"
  https_traffic_only_enabled        = true
  infrastructure_encryption_enabled = true
  shared_access_key_enabled         = false
  allow_nested_items_to_be_public   = false
  cross_tenant_replication_enabled  = false
  # Enabled only so trusted Azure services can write, under CCB-2027-022.
  public_network_access_enabled = true
  tags                          = merge(var.tags, { policy-exemption = "CCB-2027-022" })

  network_rules {
    default_action             = "Deny"
    bypass                     = ["AzureServices"]
    ip_rules                   = []
    virtual_network_subnet_ids = []
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.flow_logs.id]
  }

  customer_managed_key {
    key_vault_key_id          = "${trimsuffix(var.key_vault_uri, "/")}/keys/flow-logs"
    user_assigned_identity_id = azurerm_user_assigned_identity.flow_logs.id
  }

  depends_on = [azurerm_role_assignment.flow_log_key]
}

# Azure Policy's side of the exemption, on this one account and this one policy.
resource "azurerm_resource_policy_exemption" "flow_logs" {
  name                            = "flow-log-storage"
  display_name                    = "Flow log storage, CCB-2027-022"
  resource_id                     = azurerm_storage_account.flow_logs.id
  policy_assignment_id            = var.il5_baseline_assignment_id
  policy_definition_reference_ids = ["kestrel-storage-public-network-disabled"]
  exemption_category              = "Mitigated"
  description                     = "Network Watcher writes flow logs only as a trusted Azure service. The account denies every network but trusted services, and keeps its customer-managed key."
}

output "workspace" {
  description = "What each flow log's traffic analytics needs."
  value = {
    resource_id = azurerm_log_analytics_workspace.security.id
    id          = azurerm_log_analytics_workspace.security.workspace_id
    region      = azurerm_log_analytics_workspace.security.location
  }
}

output "flow_log_storage_account_id" {
  value = azurerm_storage_account.flow_logs.id
}

# The data center's Splunk heavy forwarder reads the export hub and queries the workspace
# for the tables data export cannot send, AzureDiagnostics among them. It holds read
# roles only, and signs in as the application the Entra root builds. DE-2.2.8.
resource "azurerm_role_assignment" "splunk_export_reader" {
  scope                = azurerm_eventhub.export.id
  role_definition_name = "Azure Event Hubs Data Receiver"
  principal_id         = var.splunk_inputs_principal_id
}

resource "azurerm_role_assignment" "splunk_workspace_reader" {
  scope                = azurerm_log_analytics_workspace.security.id
  role_definition_name = "Log Analytics Reader"
  principal_id         = var.splunk_inputs_principal_id
}

# A direct alert on every cloud break-glass sign-in, so losing the data center, and Splunk
# with it, does not silence one. ID-4.6.4, under AMP Section 11. The accounts come from
# infra/identity/break-glass.yaml, and the same sign-ins raise a Splunk finding as well.
locals {
  break_glass = yamldecode(file("${path.module}/../../identity/break-glass.yaml"))
  break_glass_upns = flatten([
    for s in local.break_glass.sets : [for a in s.accounts : a.upn if try(a.upn, null) != null]
  ])
}

resource "azurerm_monitor_action_group" "break_glass" {
  name                = "ag-kestrel-break-glass"
  resource_group_name = azurerm_resource_group.logging.name
  short_name          = "breakglass"
  tags                = var.tags

  dynamic "email_receiver" {
    for_each = var.break_glass_alert_recipients
    content {
      name                    = email_receiver.key
      email_address           = email_receiver.value
      use_common_alert_schema = true
    }
  }
}

resource "azurerm_monitor_scheduled_query_rules_alert_v2" "break_glass" {
  name                 = "sqr-kestrel-break-glass-sign-in"
  resource_group_name  = azurerm_resource_group.logging.name
  location             = var.location
  display_name         = "Cloud break-glass sign-in"
  description          = "A cloud break-glass account signed in or tried to. AMP Section 11."
  scopes               = [azurerm_log_analytics_workspace.security.id]
  severity             = 0
  evaluation_frequency = "PT5M"
  window_duration      = "PT5M"
  enabled              = true
  tags                 = var.tags

  criteria {
    query                   = <<-QUERY
      SigninLogs
      | where UserPrincipalName in~ (${join(", ", [for u in local.break_glass_upns : "\"${u}\""])})
      | summarize Attempts = count() by UserPrincipalName
    QUERY
    time_aggregation_method = "Total"
    metric_measure_column   = "Attempts"
    operator                = "GreaterThan"
    threshold               = 0

    dimension {
      name     = "UserPrincipalName"
      operator = "Include"
      values   = ["*"]
    }

    failing_periods {
      minimum_failing_periods_to_trigger_alert = 1
      number_of_evaluation_periods             = 1
    }
  }

  action {
    action_groups = [azurerm_monitor_action_group.break_glass.id]
  }
}
