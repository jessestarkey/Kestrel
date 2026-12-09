# Tests for the DMZ edge, against a mock provider so they need no tenant.
# Run from infra/landing-zone/edge: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-edge/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-dmz-appgw" }
  }
  mock_resource "azurerm_web_application_firewall_policy" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-edge/providers/Microsoft.Network/applicationGatewayWebApplicationFirewallPolicies/waf-dmz-edge" }
  }
  mock_resource "azurerm_application_gateway" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-edge/providers/Microsoft.Network/applicationGateways/agw-dmz-edge" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_gateway_is_private_only" {
  command = plan

  assert {
    condition     = alltrue([for f in azurerm_application_gateway.edge.frontend_ip_configuration : f.public_ip_address_id == null && f.private_ip_address == var.frontend_ip])
    error_message = "The gateway has only a private frontend."
  }
}

run "every_app_has_one_https_listener_and_http_only_redirects" {
  command = plan

  assert {
    condition     = length([for l in azurerm_application_gateway.edge.http_listener : l if l.protocol == "Https"]) == length(var.apps)
    error_message = "Each application gets one HTTPS listener."
  }
  assert {
    condition     = alltrue([for r in azurerm_application_gateway.edge.request_routing_rule : startswith(r.http_listener_name, "https-") || r.redirect_configuration_name != null])
    error_message = "Plain HTTP is only ever redirected, never routed to a backend."
  }
  assert {
    condition     = alltrue([for r in azurerm_application_gateway.edge.redirect_configuration : r.redirect_type == "Permanent" && startswith(r.target_listener_name, "https-")])
    error_message = "Every redirect goes to the application's HTTPS listener."
  }
  assert {
    condition     = alltrue([for b in azurerm_application_gateway.edge.backend_http_settings : b.protocol == "Https" && b.port == 443])
    error_message = "Backends are reached over HTTPS."
  }
}

run "tls_is_cnsa_only" {
  command = plan

  assert {
    condition     = azurerm_application_gateway.edge.ssl_policy[0].min_protocol_version == "TLSv1_2" && azurerm_application_gateway.edge.ssl_policy[0].policy_type == "CustomV2"
    error_message = "TLS 1.2 is the floor."
  }
}

run "the_waf_blocks_and_rate_limits_each_app" {
  command = plan

  assert {
    condition     = azurerm_web_application_firewall_policy.edge.policy_settings[0].mode == "Prevention"
    error_message = "The WAF blocks rather than detects."
  }
  assert {
    condition     = length([for r in azurerm_web_application_firewall_policy.edge.custom_rules : r if r.rule_type == "RateLimitRule"]) == length(var.apps)
    error_message = "Each application has its own rate limit."
  }
}

run "a_non_cnsa_suite_is_rejected" {
  command = plan
  variables {
    cipher_suites = ["TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256"]
  }
  expect_failures = [var.cipher_suites]
}

run "a_public_backend_is_rejected" {
  command = plan
  variables {
    apps = { bad = { host = "bad.kestrel.mil", backend = "bad.example.com", health_path = "/", requests_per_minute = 60, phase = 2 } }
  }
  expect_failures = [var.apps]
}

run "analysts_get_tls_1_3_and_partners_cnsa_tls_1_2" {
  command = plan

  assert {
    condition     = one([for p in azurerm_application_gateway.edge.ssl_profile : p if p.name == "tls13"]).ssl_policy[0].min_protocol_version == "TLSv1_3"
    error_message = "The tls13 profile takes TLS 1.3 only."
  }
  assert {
    condition     = alltrue([for l in azurerm_application_gateway.edge.http_listener : l.protocol != "Https" || l.ssl_profile_name == (l.name == "https-partner-api" ? null : "tls13")])
    error_message = "Every HTTPS listener but the partner API's takes TLS 1.3 only."
  }
}

run "backends_verify_against_the_program_root" {
  command = plan

  assert {
    condition     = one(azurerm_application_gateway.edge.trusted_root_certificate).name == "kestrel-root-ca"
    error_message = "The gateway trusts the program root."
  }
  assert {
    condition     = alltrue([for b in azurerm_application_gateway.edge.backend_http_settings : b.trusted_root_certificate_names == tolist(["kestrel-root-ca"])])
    error_message = "Every backend must present a certificate that chains to the program root."
  }
}

run "a_pinned_root_version_is_rejected" {
  command = plan
  variables {
    trusted_root_secret_id = "https://kv-kestrel-dmz.vault.usgovcloudapi.net/secrets/kestrel-root-ca/0123456789abcdef0123456789abcdef"
  }
  expect_failures = [var.trusted_root_secret_id]
}
