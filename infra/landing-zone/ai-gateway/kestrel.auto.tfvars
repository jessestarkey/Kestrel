# The AI gateway in ML Prod. IDs are notional placeholders. Each caller's application ID
# is its workload identity's client ID, added when its service is deployed.
subscription_id            = "00000000-0000-0000-0000-000000000006"
apim_subnet_id             = "/subscriptions/00000000-0000-0000-0000-000000000006/resourceGroups/rg-ml-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-ml-prod/subnets/snet-apim"
apim_publisher_email       = "ml-team@kestrel.mil"
tenant_id                  = "00000000-0000-0000-0000-00000000a000"
gateway_audience           = "api://kestrel-ai-gateway"
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

caller_app_ids = {
  llm-assistant    = "00000000-0000-0000-0000-00000000a101"
  report-index     = "00000000-0000-0000-0000-00000000a102"
  planning-agent   = "00000000-0000-0000-0000-00000000a103"
  coding-agent     = "00000000-0000-0000-0000-00000000a104"
  alert-triage     = "00000000-0000-0000-0000-00000000a105"
  analyst-portal   = "00000000-0000-0000-0000-00000000a106"
  detection-ingest = "00000000-0000-0000-0000-00000000a107"
}

tags = {
  owner-team          = "ML"
  segment             = "ML Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}
