# Values every spoke shares: the cloud hub and the shared services in Platform Prod.
# Resource IDs are notional placeholders until the hub is deployed.
hub_vnet_id                = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/virtualNetworks/vnet-hub"
hub_firewall_ip            = "10.20.0.4"
dns_servers                = ["10.20.74.4", "10.20.74.5"]
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
