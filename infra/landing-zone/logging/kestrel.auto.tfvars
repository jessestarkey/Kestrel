# The cloud logging path, in Platform Prod. IDs are notional placeholders.
subscription_id                = "00000000-0000-0000-0000-000000000004"
private_endpoint_subnet_id     = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-plat-prod/subnets/private-endpoints"
servicebus_private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.servicebus.usgovcloudapi.net"
monitor_private_dns_zone_ids = [
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.monitor.azure.us",
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.adx.monitor.azure.us",
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.oms.opinsights.azure.us",
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.ods.opinsights.azure.us",
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.agentsvc.azure-automation.us",
  "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.usgovcloudapi.net",
]
key_vault_id               = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-plat-prod"
key_vault_uri              = "https://kv-kestrel-plat-prod.vault.usgovcloudapi.net/"
il5_baseline_assignment_id = "/providers/Microsoft.Management/managementGroups/kestrel/providers/Microsoft.Authorization/policyAssignments/kestrel-il5-baseline"

# Entra ID's categories, each landing in the table of the same subject below.
entra_log_categories = [
  "SignInLogs", "NonInteractiveUserSignInLogs", "ServicePrincipalSignInLogs",
  "ManagedIdentitySignInLogs", "AuditLogs", "ProvisioningLogs",
  # Entra ID Protection's risk records, for identity threat detection. DE-1.8.5.
  "RiskyUsers", "UserRiskEvents", "RiskyServicePrincipals", "ServicePrincipalRiskEvents",
]

# Every table a KESTREL diagnostic setting writes, except AzureDiagnostics, which data export
# cannot send and Splunk queries instead. check_log_routing.py keeps the two lists in step.
exported_tables = [
  "AzureActivity", "SigninLogs", "AuditLogs",
  "AADNonInteractiveUserSignInLogs", "AADServicePrincipalSignInLogs",
  "AADManagedIdentitySignInLogs", "AADProvisioningLogs",
  "StorageBlobLogs", "StorageFileLogs", "StorageQueueLogs", "StorageTableLogs",
  "AKSAudit", "AKSControlPlane",
  "AGWFirewallLogs", "AGWAccessLogs",
  "ApiManagementGatewayLogs", "ApiManagementWebSocketConnectionLogs", "APIMDevPortalAuditDiagnosticLog",
  "ApiManagementGatewayLlmLog", "ApiManagementGatewayMCPLog",
  "NTANetAnalytics", "NTAIpDetails", "LAQueryLogs", "LAJobLogs", "LASummaryLogs",
  "ContainerRegistryLoginEvents", "ContainerRegistryRepositoryEvents", "ContainerEvent", "ContainerInstanceLog",
  "AmlComputeClusterEvent", "AmlComputeCpuGpuUtilization", "AmlComputeJobEvent", "AmlRunStatusChangedEvent",
  "AmlComputeInstanceEvent", "AmlDataLabelEvent", "AmlDataSetEvent", "AmlDataStoreEvent", "AmlDeploymentEvent",
  "AmlEnvironmentEvent", "AmlInferencingEvent", "AmlModelsEvent", "AmlPipelineEvent", "AmlRunEvent",
  "WVDCheckpoints", "WVDErrors", "WVDManagement", "WVDConnections", "WVDHostRegistrations",
  "WVDConnectionNetworkData", "WVDSessionHostManagement", "WVDFeeds",
  "CDBDataPlaneRequests", "CDBMongoRequests", "CDBCassandraRequests", "CDBGremlinRequests", "CDBTableApiRequests",
  "CDBControlPlaneRequests",
  "KubeEvents", "KubePodInventory", "ContainerInventory", "KubeNodeInventory",
  "FunctionAppLogs",
  "AADUserRiskEvents", "AADRiskyUsers", "AADServicePrincipalRiskEvents", "AADRiskyServicePrincipals",
]

tags = {
  owner-team          = "Platform"
  segment             = "Platform Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}

# NOTIONAL: the Entra root's splunk_inputs_principal_id output.
splunk_inputs_principal_id = "5b1c3d2e-7a64-4f0e-9c1d-2e8f6a4b3c71"

# Who the direct cloud break-glass alert emails. KESTREL runs no mail service, so these are
# the parent organization's enterprise mail addresses. Notional.
break_glass_alert_recipients = {
  security-team-on-call = "kestrel-soc-oncall@parent.mil"
  cssp                  = "kestrel-cssp-watch@cssp.mil"
}

# Each service's Entra ID identity that sends application performance telemetry. DE-2.4.6.
# check.py holds the keys to infra/logging/coverage.yaml apm services.
apm_publishers = {
  "analyst-portal"         = "00000000-0000-0000-0000-000000000601"
  "workbench"              = "00000000-0000-0000-0000-000000000602"
  "partner-api"            = "00000000-0000-0000-0000-000000000603"
  "analyst-assistant"      = "00000000-0000-0000-0000-000000000604"
  "cloud-detection"        = "00000000-0000-0000-0000-000000000605"
  "coding-agent"           = "00000000-0000-0000-0000-000000000606"
  "mission-planning-agent" = "00000000-0000-0000-0000-000000000607"
  "feedback-endpoint"      = "00000000-0000-0000-0000-000000000608"
  "alert-triage"           = "00000000-0000-0000-0000-000000000609"
  "imagery-sanitizing"     = "00000000-0000-0000-0000-000000000610"
}
