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
]

# Each of these is outside Microsoft's list of tables data export does not support.
exported_tables = [
  "AzureActivity", "AzureDiagnostics", "SigninLogs", "AuditLogs",
  "AADNonInteractiveUserSignInLogs", "AADServicePrincipalSignInLogs",
  "AADManagedIdentitySignInLogs", "AADProvisioningLogs",
  "StorageBlobLogs", "StorageFileLogs", "StorageQueueLogs", "StorageTableLogs",
  "AKSAudit", "AKSAuditAdmin", "AKSControlPlane",
  "AGWFirewallLogs", "AGWAccessLogs", "ApiManagementGatewayLogs",
  "NTANetAnalytics", "NTAIpDetails", "LAQueryLogs",
]

tags = {
  owner-team     = "Platform"
  segment        = "Platform Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
