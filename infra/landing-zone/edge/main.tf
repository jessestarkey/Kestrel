# The DMZ's edge: Application Gateway WAF v2 in front of every user-facing application.
# NE-2.2.3, with the WAF itself under the Application focus area.
#
# The gateway is a private deployment, with no public IP. Users arrive through DISA's
# internet access points and the Boundary Cloud Access Point, then the cloud hub, to its
# private frontend. Each application gets one HTTPS listener, and plain HTTP is only
# ever redirected. Each listener takes TLS 1.3 only, through the tls13 profile, unless
# its application is held at TLS 1.2 with CNSA cipher suites until its clients move, as
# the partner API is. DA-3.2 and NSA advisory PP-26-4956. Application Gateway always
# offers both TLS 1.3 suites, AES-256 and AES-128, and neither their order nor the key
# exchange groups can be set through the provider, so AES-128 is recorded in the
# cryptographic inventory as a residual. Backends are reached over HTTPS and must present
# a certificate that chains to the program root, which the gateway trusts from the DMZ's
# Key Vault. DA-2.2.2. The WAF policy blocks in Prevention mode, and each application
# has its own request rate limit.

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.subscription_id
}

resource "azurerm_resource_group" "edge" {
  name     = "rg-dmz-edge"
  location = var.location
  tags     = var.tags
}

resource "azurerm_user_assigned_identity" "gateway" {
  name                = "id-dmz-appgw"
  location            = var.location
  resource_group_name = azurerm_resource_group.edge.name
  tags                = var.tags
}

resource "azurerm_web_application_firewall_policy" "edge" {
  name                = "waf-dmz-edge"
  location            = var.location
  resource_group_name = azurerm_resource_group.edge.name
  tags                = var.tags

  policy_settings {
    enabled                     = true
    mode                        = "Prevention"
    request_body_check          = true
    max_request_body_size_in_kb = 128
  }

  managed_rules {
    managed_rule_set {
      type    = "OWASP"
      version = "3.2"
    }
  }

  dynamic "custom_rules" {
    for_each = { for i, k in sort(keys(var.apps)) : k => i }
    content {
      name                 = "ratelimit${replace(custom_rules.key, "-", "")}"
      priority             = 10 + custom_rules.value
      rule_type            = "RateLimitRule"
      rate_limit_duration  = "OneMin"
      rate_limit_threshold = var.apps[custom_rules.key].requests_per_minute
      group_rate_limit_by  = "ClientAddr"
      action               = "Block"

      match_conditions {
        match_variables {
          variable_name = "RequestHeaders"
          selector      = "Host"
        }
        operator     = "Equal"
        match_values = [var.apps[custom_rules.key].host]
      }
    }
  }
}

resource "azurerm_application_gateway" "edge" {
  name                = "agw-dmz-edge"
  location            = var.location
  resource_group_name = azurerm_resource_group.edge.name
  zones               = ["1", "2", "3"]
  firewall_policy_id  = azurerm_web_application_firewall_policy.edge.id
  tags                = var.tags

  sku {
    name = "WAF_v2"
    tier = "WAF_v2"
  }

  autoscale_configuration {
    min_capacity = 2
    max_capacity = 10
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.gateway.id]
  }

  gateway_ip_configuration {
    name      = "edge"
    subnet_id = var.edge_subnet_id
  }

  # Private frontend only. A private deployment needs no public IP.
  frontend_ip_configuration {
    name                          = "private"
    subnet_id                     = var.edge_subnet_id
    private_ip_address            = var.frontend_ip
    private_ip_address_allocation = "Static"
  }

  frontend_port {
    name = "https"
    port = 443
  }

  frontend_port {
    name = "http"
    port = 80
  }

  ssl_policy {
    policy_type          = "CustomV2"
    min_protocol_version = "TLSv1_2"
    cipher_suites        = var.cipher_suites
  }

  # TLS 1.3 only. Its suites are implicit and fixed, so the list below, the CNSA TLS 1.2
  # suites, never comes into play while the minimum is TLS 1.3.
  ssl_profile {
    name = "tls13"
    ssl_policy {
      policy_type          = "CustomV2"
      min_protocol_version = "TLSv1_3"
      cipher_suites        = var.cipher_suites
    }
  }

  ssl_certificate {
    name                = "edge"
    key_vault_secret_id = var.certificate_secret_id
  }

  # The program root, so backends' program PKI certificates verify. Version 2 of the
  # gateway trusts only well-known authorities otherwise.
  trusted_root_certificate {
    name                = "kestrel-root-ca"
    key_vault_secret_id = var.trusted_root_secret_id
  }

  dynamic "backend_address_pool" {
    for_each = var.apps
    content {
      name  = "pool-${backend_address_pool.key}"
      fqdns = [backend_address_pool.value.backend]
    }
  }

  dynamic "probe" {
    for_each = var.apps
    content {
      name                                      = "probe-${probe.key}"
      protocol                                  = "Https"
      path                                      = probe.value.health_path
      interval                                  = 30
      timeout                                   = 10
      unhealthy_threshold                       = 3
      pick_host_name_from_backend_http_settings = true
    }
  }

  dynamic "backend_http_settings" {
    for_each = var.apps
    content {
      name                                = "https-${backend_http_settings.key}"
      cookie_based_affinity               = "Disabled"
      port                                = 443
      protocol                            = "Https"
      request_timeout                     = 60
      pick_host_name_from_backend_address = true
      probe_name                          = "probe-${backend_http_settings.key}"
      trusted_root_certificate_names      = ["kestrel-root-ca"]
    }
  }

  dynamic "http_listener" {
    for_each = var.apps
    content {
      name                           = "https-${http_listener.key}"
      frontend_ip_configuration_name = "private"
      frontend_port_name             = "https"
      protocol                       = "Https"
      ssl_certificate_name           = "edge"
      ssl_profile_name               = http_listener.value.tls == "1.3" ? "tls13" : null
      host_name                      = http_listener.value.host
      require_sni                    = true
    }
  }

  dynamic "http_listener" {
    for_each = var.apps
    content {
      name                           = "http-${http_listener.key}"
      frontend_ip_configuration_name = "private"
      frontend_port_name             = "http"
      protocol                       = "Http"
      host_name                      = http_listener.value.host
    }
  }

  dynamic "redirect_configuration" {
    for_each = var.apps
    content {
      name                 = "to-https-${redirect_configuration.key}"
      redirect_type        = "Permanent"
      target_listener_name = "https-${redirect_configuration.key}"
      include_path         = true
      include_query_string = true
    }
  }

  dynamic "request_routing_rule" {
    for_each = { for i, k in sort(keys(var.apps)) : k => i }
    content {
      name                       = "route-${request_routing_rule.key}"
      priority                   = 100 + request_routing_rule.value
      rule_type                  = "Basic"
      http_listener_name         = "https-${request_routing_rule.key}"
      backend_address_pool_name  = "pool-${request_routing_rule.key}"
      backend_http_settings_name = "https-${request_routing_rule.key}"
    }
  }

  dynamic "request_routing_rule" {
    for_each = { for i, k in sort(keys(var.apps)) : k => i }
    content {
      name                        = "redirect-${request_routing_rule.key}"
      priority                    = 500 + request_routing_rule.value
      rule_type                   = "Basic"
      http_listener_name          = "http-${request_routing_rule.key}"
      redirect_configuration_name = "to-https-${request_routing_rule.key}"
    }
  }
}

# Resource-specific tables, because data export cannot send AzureDiagnostics. The access
# and firewall logs land in AGWAccessLogs and AGWFirewallLogs, which the workspace exports
# to Splunk. Performance logs carry no security events and are left off.
resource "azurerm_monitor_diagnostic_setting" "edge" {
  name                           = "to-security-logging"
  target_resource_id             = azurerm_application_gateway.edge.id
  log_analytics_workspace_id     = var.log_analytics_workspace_id
  log_analytics_destination_type = "Dedicated"

  enabled_log {
    category = "ApplicationGatewayAccessLog"
  }
  enabled_log {
    category = "ApplicationGatewayFirewallLog"
  }
}
