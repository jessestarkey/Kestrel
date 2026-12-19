# The DMZ's edge. IDs are notional placeholders, and addresses come from the DMZ's edge
# subnet. Each application's listener goes live in the phase its application does.
subscription_id            = "00000000-0000-0000-0000-000000000001"
edge_subnet_id             = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-network/providers/Microsoft.Network/virtualNetworks/vnet-dmz/subnets/snet-edge"
frontend_ip                = "10.20.16.10"
apim_subnet_id             = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-network/providers/Microsoft.Network/virtualNetworks/vnet-dmz/subnets/snet-apim"
apim_publisher_email       = "platform-team@kestrel.mil"
certificate_secret_id      = "https://kv-kestrel-dmz.vault.usgovcloudapi.net/secrets/edge-tls"
trusted_root_secret_id     = "https://kv-kestrel-dmz.vault.usgovcloudapi.net/secrets/kestrel-root-ca"
log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"

cipher_suites = [
  "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384",
  "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",
]

apps = {
  access-proxy   = { host = "access.kestrel.mil", backend = "proxy.dmz.az.kestrel.mil", health_path = "/ping", requests_per_minute = 600, phase = 1 }
  analyst-portal = { host = "portal.kestrel.mil", backend = "portal.mt1-prod.az.kestrel.mil", health_path = "/healthz", requests_per_minute = 600, phase = 2, client_code = "first-party" }
  workbench      = { host = "workbench.kestrel.mil", backend = "workbench.mt2-prod.az.kestrel.mil", health_path = "/healthz", requests_per_minute = 600, phase = 2, client_code = "first-party" }
  # Held at TLS 1.2 with CNSA suites until each partner confirms TLS 1.3, as the cryptographic inventory records.
  partner-api  = { host = "partner-api.kestrel.mil", backend = "apim.dmz.az.kestrel.mil", health_path = "/status-0123456789abcdef", requests_per_minute = 300, phase = 2, tls = "1.2", client_code = "none" }
  confluence   = { host = "confluence.kestrel.mil", backend = "confluence.plat-prod.az.kestrel.mil", health_path = "/status", requests_per_minute = 600, phase = 1 }
  service-desk = { host = "servicedesk.kestrel.mil", backend = "servicedesk.plat-prod.az.kestrel.mil", health_path = "/status", requests_per_minute = 600, phase = 1 }
  assistant    = { host = "assistant.kestrel.mil", backend = "assistant.mt1-prod.az.kestrel.mil", health_path = "/healthz", requests_per_minute = 120, phase = 2, client_code = "first-party" }
}

tags = {
  owner-team          = "Platform"
  segment             = "DMZ"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "public"
  end-of-support      = "service-managed"
}
