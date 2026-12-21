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
# Key Vault. DA-2.2.2.
#
# Each application has its own WAF policy, bound to its listeners, built from
# infra/network/waf.yaml: the shared managed rule set, its mode, its request rate limit,
# the methods it accepts, the paths refused from outside, and its whole-application
# ceiling (NE-2.5.2). A gateway-level policy in Prevention mode covers any listener left
# without one. NE-2.6.1 to NE-2.6.4.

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

locals {
  waf = yamldecode(file("${path.module}/../../network/waf.yaml"))
  # Each application's entry, with blocking defaults, so a missing entry fails the
  # policy's precondition rather than the plan.
  app_waf = { for k in keys(var.apps) : k => merge({ mode = "Prevention", methods = [], blocked_paths = [], sign_in_paths = [] }, try(local.waf.applications[k], {})) }

  # KESTREL's own web applications serve all their client code themselves, with no
  # third-party scripts, fonts, or analytics, so the browser may load only from the
  # application's own origin. A COTS product keeps the policy its vendor sets. AP-2.9.2.
  first_party_hosts = sort([for a in values(var.apps) : a.host if a.client_code == "first-party"])
  content_security_policy = join("; ", [
    "default-src 'self'", "script-src 'self'", "style-src 'self'", "font-src 'self'", "img-src 'self' data:",
    "connect-src 'self'", "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'none'",
  ])
}

# The gateway-level policy. Every listener has its own application's policy, so this one
# applies only to a listener added without one, and it blocks.
resource "azurerm_web_application_firewall_policy" "edge" {
  name                = "waf-dmz-edge"
  location            = var.location
  resource_group_name = azurerm_resource_group.edge.name
  tags                = var.tags

  policy_settings {
    enabled                          = true
    mode                             = "Prevention"
    request_body_check               = local.waf.policy_settings.request_body_check
    request_body_enforcement         = local.waf.policy_settings.request_body_enforcement
    request_body_inspect_limit_in_kb = local.waf.policy_settings.request_body_inspect_limit_in_kb
    max_request_body_size_in_kb      = local.waf.policy_settings.max_request_body_size_in_kb
    file_upload_enforcement          = local.waf.policy_settings.file_upload_enforcement
    file_upload_limit_in_mb          = local.waf.policy_settings.file_upload_limit_in_mb
  }

  managed_rules {
    managed_rule_set {
      type    = local.waf.managed_rule_set.type
      version = local.waf.managed_rule_set.version
    }
    # Bot protection, NE-2.6.6: bad bots blocked, good bots allowed, unknown bots logged.
    managed_rule_set {
      type    = local.waf.bot_rule_set.type
      version = local.waf.bot_rule_set.version
    }
  }
}

# One policy per application, bound to its listeners below. NE-2.6.2 and NE-2.6.3.
resource "azurerm_web_application_firewall_policy" "app" {
  for_each            = var.apps
  name                = "waf-dmz-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.edge.name
  tags                = var.tags

  policy_settings {
    enabled                          = true
    mode                             = local.app_waf[each.key].mode
    request_body_check               = local.waf.policy_settings.request_body_check
    request_body_enforcement         = local.waf.policy_settings.request_body_enforcement
    request_body_inspect_limit_in_kb = local.waf.policy_settings.request_body_inspect_limit_in_kb
    max_request_body_size_in_kb      = local.waf.policy_settings.max_request_body_size_in_kb
    file_upload_enforcement          = local.waf.policy_settings.file_upload_enforcement
    file_upload_limit_in_mb          = local.waf.policy_settings.file_upload_limit_in_mb
  }

  managed_rules {
    managed_rule_set {
      type    = local.waf.managed_rule_set.type
      version = local.waf.managed_rule_set.version
    }
    # Bot protection, NE-2.6.6: bad bots blocked, good bots allowed, unknown bots logged.
    managed_rule_set {
      type    = local.waf.bot_rule_set.type
      version = local.waf.bot_rule_set.version
    }
  }

  # Any method the application's clients do not use is refused.
  custom_rules {
    name      = "methods"
    priority  = 10
    rule_type = "MatchRule"
    action    = "Block"
    match_conditions {
      match_variables {
        variable_name = "RequestMethod"
      }
      operator           = "Equal"
      negation_condition = true
      match_values       = local.app_waf[each.key].methods
    }
  }

  # Administration paths are refused from outside.
  dynamic "custom_rules" {
    for_each = length(local.app_waf[each.key].blocked_paths) > 0 ? [1] : []
    content {
      name      = "adminpaths"
      priority  = 20
      rule_type = "MatchRule"
      action    = "Block"
      match_conditions {
        match_variables {
          variable_name = "RequestUri"
        }
        operator     = "BeginsWith"
        transforms   = ["Lowercase", "UrlDecode"]
        match_values = local.app_waf[each.key].blocked_paths
      }
    }
  }

  # Sign-in paths get a far lower per-client limit than the whole application, so
  # password spraying is throttled first. NE-2.6.6.
  dynamic "custom_rules" {
    for_each = length(local.app_waf[each.key].sign_in_paths) > 0 ? [1] : []
    content {
      name                 = "signinlimit"
      priority             = 25
      rule_type            = "RateLimitRule"
      rate_limit_duration  = "OneMin"
      rate_limit_threshold = local.waf.sign_in_limit.requests_per_minute
      group_rate_limit_by  = "ClientAddr"
      action               = "Block"

      match_conditions {
        match_variables {
          variable_name = "RequestHeaders"
          selector      = "Host"
        }
        operator     = "Equal"
        match_values = [each.value.host]
      }
      match_conditions {
        match_variables {
          variable_name = "RequestUri"
        }
        operator     = "BeginsWith"
        transforms   = ["Lowercase", "UrlDecode"]
        match_values = [for s in local.app_waf[each.key].sign_in_paths : lower(s)]
      }
    }
  }

  custom_rules {
    name                 = "ratelimit"
    priority             = 30
    rule_type            = "RateLimitRule"
    rate_limit_duration  = "OneMin"
    rate_limit_threshold = each.value.requests_per_minute
    group_rate_limit_by  = "ClientAddr"
    action               = "Block"

    match_conditions {
      match_variables {
        variable_name = "RequestHeaders"
        selector      = "Host"
      }
      operator     = "Equal"
      match_values = [each.value.host]
    }
  }

  # The whole application's ceiling, counted across every client, so a request flood
  # spread across many addresses, each under the per-client limit, is still refused.
  # NE-2.5.2, under infra/network/ddos.yaml.
  custom_rules {
    name                 = "floodceiling"
    priority             = 35
    rule_type            = "RateLimitRule"
    rate_limit_duration  = "OneMin"
    rate_limit_threshold = local.app_waf[each.key].ceiling_per_minute
    group_rate_limit_by  = "None"
    action               = "Block"

    match_conditions {
      match_variables {
        variable_name = "RequestHeaders"
        selector      = "Host"
      }
      operator     = "Equal"
      match_values = [each.value.host]
    }
  }

  lifecycle {
    precondition {
      condition     = contains(keys(local.waf.applications), each.key)
      error_message = "Every application needs an entry in infra/network/waf.yaml."
    }
    precondition {
      condition     = try(local.app_waf[each.key].ceiling_per_minute, 0) >= 5 * each.value.requests_per_minute
      error_message = "Each application's ceiling sits at least five times above its per-client limit (infra/network/ddos.yaml)."
    }
    precondition {
      condition     = contains(["Prevention", "Detection"], local.app_waf[each.key].mode) && (local.app_waf[each.key].mode == "Prevention" || can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", try(local.app_waf[each.key].detection_since, ""))))
      error_message = "A policy blocks in Prevention mode, or records the day it entered Detection mode for tuning."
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
      firewall_policy_id             = azurerm_web_application_firewall_policy.app[http_listener.key].id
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
      firewall_policy_id             = azurerm_web_application_firewall_policy.app[http_listener.key].id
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
      rewrite_rule_set_name      = "client-identity"
    }
  }

  # The client certificate identity API Management reads. The edge overwrites both headers
  # on every request with what it verified itself, so a client cannot supply its own, and
  # a request with no verified certificate reaches the backend without them. NE-2.6.7.
  rewrite_rule_set {
    name = "client-identity"
    rewrite_rule {
      name          = "client-identity"
      rule_sequence = 100
      request_header_configuration {
        header_name  = local.api.gateway.fingerprint_header
        header_value = "{var_client_certificate_fingerprint}"
      }
      request_header_configuration {
        header_name  = local.api.gateway.verification_header
        header_value = "{var_client_certificate_verification}"
      }
    }
    # The content security policy, on every response from KESTREL's own web
    # applications, replacing any the backend sent. AP-2.9.2.
    dynamic "rewrite_rule" {
      for_each = length(local.first_party_hosts) > 0 ? [1] : []
      content {
        name          = "content-security-policy"
        rule_sequence = 110
        condition {
          variable    = "var_host"
          pattern     = "^(${join("|", [for h in local.first_party_hosts : replace(h, ".", "\\.")])})$"
          ignore_case = true
        }
        response_header_configuration {
          header_name  = "Content-Security-Policy"
          header_value = local.content_security_policy
        }
      }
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
