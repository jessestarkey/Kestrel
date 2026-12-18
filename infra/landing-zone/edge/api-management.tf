# API Management in the DMZ's apim subnet, behind the edge's WAF. NE-2.6.7 and NE-2.6.8,
# from infra/network/api-protection.yaml.
#
# The instance is injected in internal mode, so it has no public endpoint, and the edge
# reaches it by its private address. Each API is imported from its published schema, so a
# route the schema does not declare does not exist at the gateway. The gateway policy
# admits only a registered partner system's verified certificate, and each API's policy
# validates every parameter and body against the schema. Gateway logs go to the security
# workspace in resource-specific mode, which exports them to Splunk.

locals {
  api = yamldecode(file("${path.module}/../../network/api-protection.yaml"))
  # Each registered partner system's certificate fingerprint and nation, as C# dictionary
  # entries for the gateway policy.
  partner_map = join(", ", [for p in local.api.partners : "{ \"${p.fingerprint}\", \"${p.nation}\" }"])
}

# The management plane takes no public traffic. Azure requires public access on while
# an instance is created, so the first build needs a one-time exemption from the board
# before this setting applies. NE-2.6.7.
resource "azurerm_api_management" "gateway" {
  name                          = local.api.gateway.name
  location                      = var.location
  resource_group_name           = azurerm_resource_group.edge.name
  publisher_name                = "KESTREL Platform Team"
  publisher_email               = var.apim_publisher_email
  sku_name                      = "Premium_1"
  zones                         = ["1"]
  virtual_network_type          = "Internal"
  public_network_access_enabled = false
  tags                          = var.tags

  virtual_network_configuration {
    subnet_id = var.apim_subnet_id
  }

  identity {
    type = "SystemAssigned"
  }

  # TLS 1.2 and later only, on both sides, with no legacy protocols or ciphers.
  security {
    backend_ssl30_enabled                               = false
    backend_tls10_enabled                               = false
    backend_tls11_enabled                               = false
    frontend_ssl30_enabled                              = false
    frontend_tls10_enabled                              = false
    frontend_tls11_enabled                              = false
    tls_ecdhe_ecdsa_with_aes128_cbc_sha_ciphers_enabled = false
    tls_ecdhe_ecdsa_with_aes256_cbc_sha_ciphers_enabled = false
    tls_ecdhe_rsa_with_aes128_cbc_sha_ciphers_enabled   = false
    tls_ecdhe_rsa_with_aes256_cbc_sha_ciphers_enabled   = false
    tls_rsa_with_aes128_cbc_sha256_ciphers_enabled      = false
    tls_rsa_with_aes128_cbc_sha_ciphers_enabled         = false
    tls_rsa_with_aes128_gcm_sha256_ciphers_enabled      = false
    tls_rsa_with_aes256_cbc_sha256_ciphers_enabled      = false
    tls_rsa_with_aes256_cbc_sha_ciphers_enabled         = false
    tls_rsa_with_aes256_gcm_sha384_ciphers_enabled      = false
    triple_des_ciphers_enabled                          = false
  }
}

# The gateway policy, applied to every API. NE-2.6.8.
resource "azurerm_api_management_policy" "gateway" {
  api_management_id = azurerm_api_management.gateway.id
  xml_content = templatefile("${path.module}/policies/global.xml.tftpl", {
    fingerprint_header  = local.api.gateway.fingerprint_header
    verification_header = local.api.gateway.verification_header
    partner_map         = local.partner_map
  })
}

resource "azurerm_api_management_api" "api" {
  for_each              = local.api.apis
  name                  = each.key
  resource_group_name   = azurerm_resource_group.edge.name
  api_management_name   = azurerm_api_management.gateway.name
  revision              = "1"
  display_name          = each.key
  path                  = each.value.path
  protocols             = ["https"]
  service_url           = each.value.backend
  subscription_required = false

  import {
    content_format = "openapi"
    content_value  = file("${path.module}/../../network/${each.value.schema}")
  }

  lifecycle {
    precondition {
      condition     = each.value.mode == "enforce"
      error_message = "An API enforces its schema's routes from the start."
    }
  }
}

# Each API's own policy. NE-2.6.7.
resource "azurerm_api_management_api_policy" "api" {
  for_each            = local.api.apis
  api_name            = azurerm_api_management_api.api[each.key].name
  api_management_name = azurerm_api_management.gateway.name
  resource_group_name = azurerm_resource_group.edge.name
  xml_content = templatefile("${path.module}/policies/api.xml.tftpl", {
    fingerprint_header = local.api.gateway.fingerprint_header
    calls_per_minute   = each.value.calls_per_minute
    max_body_bytes     = each.value.max_body_bytes
  })
}

resource "azurerm_monitor_diagnostic_setting" "gateway" {
  name                           = "to-security-logging"
  target_resource_id             = azurerm_api_management.gateway.id
  log_analytics_workspace_id     = var.log_analytics_workspace_id
  log_analytics_destination_type = "Dedicated"

  enabled_log {
    category = "GatewayLogs"
  }
}

# Every call is logged with the client certificate fingerprint the edge verified, so API
# abuse is tracked per caller rather than per edge address, which every call shares.
# Sampling stays at 100 percent so no refused attempt is dropped. DE-2.6.3.
resource "azurerm_api_management_diagnostic" "azure_monitor" {
  identifier               = "azuremonitor"
  resource_group_name      = azurerm_resource_group.edge.name
  api_management_name      = azurerm_api_management.gateway.name
  api_management_logger_id = "${azurerm_api_management.gateway.id}/loggers/azuremonitor"
  sampling_percentage      = 100
  always_log_errors        = true
  log_client_ip            = true
  verbosity                = "information"

  frontend_request {
    body_bytes     = 0
    headers_to_log = [local.api.gateway.fingerprint_header]
  }
}
