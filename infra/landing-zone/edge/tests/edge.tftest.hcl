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
  mock_resource "azurerm_api_management" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-dmz-edge/providers/Microsoft.ApiManagement/service/apim-kestrel-dmz" }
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
    error_message = "The gateway-level policy blocks rather than detects."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_web_application_firewall_policy.app : p.policy_settings[0].mode == "Prevention"])
    error_message = "Every application's policy blocks, since none is in a tuning stage today."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_web_application_firewall_policy.app : length([for r in p.custom_rules : r if r.name == "ratelimit" && r.rule_type == "RateLimitRule" && r.rate_limit_threshold == var.apps[k].requests_per_minute && r.match_conditions[0].match_values == tolist([var.apps[k].host])]) == 1])
    error_message = "Each application's policy carries its own rate limit."
  }
}

run "every_policy_carries_the_default_rule_set_and_enforces_body_size" {
  command = plan

  assert {
    condition = alltrue([for p in concat([azurerm_web_application_firewall_policy.edge], values(azurerm_web_application_firewall_policy.app)) :
      p.managed_rules[0].managed_rule_set[0].type == "Microsoft_DefaultRuleSet" && p.managed_rules[0].managed_rule_set[0].version == "2.1"
    && p.policy_settings[0].request_body_check && p.policy_settings[0].request_body_enforcement && p.policy_settings[0].file_upload_enforcement])
    error_message = "Every policy runs DRS 2.1, inspects the body, and enforces its size and upload limits."
  }
}

run "each_application_accepts_only_its_methods_and_refuses_admin_paths" {
  command = plan

  assert {
    condition     = alltrue([for k, p in azurerm_web_application_firewall_policy.app : one([for r in p.custom_rules : r if r.name == "methods"]).match_conditions[0].negation_condition && one([for r in p.custom_rules : r if r.name == "methods"]).action == "Block"])
    error_message = "Every policy blocks any method outside its application's list."
  }
  assert {
    condition     = one([for r in azurerm_web_application_firewall_policy.app["confluence"].custom_rules : r if r.name == "adminpaths"]).match_conditions[0].match_values == tolist(["/admin/"])
    error_message = "Confluence's administration pages are refused from outside."
  }
  assert {
    condition     = length([for r in azurerm_web_application_firewall_policy.app["access-proxy"].custom_rules : r if r.name == "adminpaths"]) == 0
    error_message = "An application with no blocked paths gets no path rule."
  }
}

run "every_policy_manages_bots_and_throttles_sign_in" {
  command = plan

  assert {
    condition = alltrue([for p in concat([azurerm_web_application_firewall_policy.edge], values(azurerm_web_application_firewall_policy.app)) :
    length([for s in p.managed_rules[0].managed_rule_set : s if s.type == "Microsoft_BotManagerRuleSet" && s.version == "1.1"]) == 1])
    error_message = "Every policy runs the Bot Manager rule set 1.1 beside the default rule set."
  }
  assert {
    condition     = one([for r in azurerm_web_application_firewall_policy.app["confluence"].custom_rules : r if r.name == "signinlimit"]).rate_limit_threshold < one([for r in azurerm_web_application_firewall_policy.app["confluence"].custom_rules : r if r.name == "ratelimit"]).rate_limit_threshold
    error_message = "Confluence's sign-in paths carry a lower limit than the whole application."
  }
  assert {
    condition     = one([for r in azurerm_web_application_firewall_policy.app["confluence"].custom_rules : r if r.name == "signinlimit"]).match_conditions[1].match_values == tolist(["/login.action", "/dologin.action", "/plugins/servlet/samlconsumer"])
    error_message = "The sign-in limit covers each of Confluence's sign-in paths."
  }
  assert {
    condition     = length([for r in azurerm_web_application_firewall_policy.app["partner-api"].custom_rules : r if r.name == "signinlimit"]) == 0
    error_message = "The partner API takes no sign-in at the edge, so it gets no sign-in limit."
  }
}

run "every_listener_is_bound_to_a_policy" {
  command = apply

  assert {
    condition     = alltrue([for l in azurerm_application_gateway.edge.http_listener : l.firewall_policy_id != null && l.firewall_policy_id != ""])
    error_message = "Every listener, HTTPS and HTTP, is bound to its application's policy."
  }
  assert {
    condition     = length(azurerm_web_application_firewall_policy.app) == length(var.apps)
    error_message = "Each application has its own policy."
  }
}

run "an_application_missing_from_the_waf_register_is_rejected" {
  command = plan
  variables {
    apps = { unregistered = { host = "new.kestrel.mil", backend = "new.plat-prod.az.kestrel.mil", health_path = "/", requests_per_minute = 60, phase = 2 } }
  }
  expect_failures = [azurerm_web_application_firewall_policy.app]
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

run "api_management_is_internal_and_refuses_legacy_tls" {
  command = plan

  assert {
    condition     = azurerm_api_management.gateway.virtual_network_type == "Internal" && azurerm_api_management.gateway.virtual_network_configuration[0].subnet_id == var.apim_subnet_id && !azurerm_api_management.gateway.public_network_access_enabled
    error_message = "API Management is injected into the apim subnet in internal mode, with no public gateway."
  }
  assert {
    condition     = !azurerm_api_management.gateway.security[0].frontend_tls10_enabled && !azurerm_api_management.gateway.security[0].frontend_tls11_enabled && !azurerm_api_management.gateway.security[0].backend_tls10_enabled && !azurerm_api_management.gateway.security[0].backend_tls11_enabled && !azurerm_api_management.gateway.security[0].triple_des_ciphers_enabled
    error_message = "API Management accepts TLS 1.2 and later only, with no legacy ciphers."
  }
  assert {
    condition     = azurerm_monitor_diagnostic_setting.gateway.log_analytics_destination_type == "Dedicated"
    error_message = "Gateway logs land in their own table, so the workspace can export them."
  }
}

run "every_api_comes_from_its_schema_and_validates_against_it" {
  command = plan

  assert {
    condition     = azurerm_api_management_api.api["partner-products"].import[0].content_format == "openapi" && !azurerm_api_management_api.api["partner-products"].subscription_required
    error_message = "The partner API is imported from its published schema."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.api["partner-products"].xml_content, "action=\"prevent\" allow-additional-properties=\"false\"") && strcontains(azurerm_api_management_api_policy.api["partner-products"].xml_content, "calls=\"60\"")
    error_message = "The partner API refuses bodies outside its schema and limits each client to 60 calls a minute."
  }
  assert {
    condition     = strcontains(azurerm_api_management_policy.gateway.xml_content, "<value>SUCCESS</value>") && strcontains(azurerm_api_management_policy.gateway.xml_content, "StringComparer.OrdinalIgnoreCase) {  }")
    error_message = "The gateway refuses unverified certificates, and with no partner registered it admits no one."
  }
}

run "every_route_sets_the_client_identity_headers_itself" {
  command = plan

  assert {
    condition     = alltrue([for r in azurerm_application_gateway.edge.request_routing_rule : r.rewrite_rule_set_name == "client-identity" if startswith(r.name, "route-")])
    error_message = "Every application's route overwrites the identity headers with what the edge verified."
  }
}

run "every_call_is_logged_with_its_caller" {
  command = plan

  assert {
    condition     = azurerm_api_management_diagnostic.azure_monitor.sampling_percentage == 100 && azurerm_api_management_diagnostic.azure_monitor.always_log_errors
    error_message = "API Management logs every call, so no refused attempt is dropped (DE-2.6.3)."
  }

  assert {
    condition     = azurerm_api_management_diagnostic.azure_monitor.frontend_request[0].headers_to_log == toset(["X-Kestrel-Client-Fingerprint"]) && azurerm_api_management_diagnostic.azure_monitor.frontend_request[0].body_bytes == 0
    error_message = "Each call records the caller's verified fingerprint and never its body."
  }
}

run "first_party_apps_load_only_their_own_client_code" {
  command = plan

  assert {
    condition     = toset(local.first_party_hosts) == toset(["assistant.kestrel.mil", "portal.kestrel.mil", "workbench.kestrel.mil"])
    error_message = "The content security policy covers KESTREL's own web applications, and no COTS product or API (AP-2.9.2)."
  }
  assert {
    condition     = strcontains(local.content_security_policy, "script-src 'self'") && strcontains(local.content_security_policy, "object-src 'none'") && !strcontains(local.content_security_policy, "unsafe-inline") && !strcontains(local.content_security_policy, "https:")
    error_message = "The browser may load scripts only from the application's own origin."
  }
  assert {
    condition     = one([for r in one(azurerm_application_gateway.edge.rewrite_rule_set).rewrite_rule : r if r.name == "content-security-policy"]).response_header_configuration[0].header_name == "Content-Security-Policy"
    error_message = "The edge sets the content security policy on every first-party response."
  }
}

run "an_unknown_client_code_is_rejected" {
  command = plan

  variables {
    apps = { odd = { host = "odd.kestrel.mil", backend = "odd.plat-prod.az.kestrel.mil", health_path = "/", requests_per_minute = 60, phase = 2, client_code = "third-party" } }
  }

  expect_failures = [var.apps]
}

run "each_application_has_a_flood_ceiling_across_all_clients" {
  command = plan

  assert {
    condition = alltrue([for k, p in azurerm_web_application_firewall_policy.app : length([for r in p.custom_rules : r if r.name == "floodceiling" && r.rule_type == "RateLimitRule"
    && r.group_rate_limit_by == "None" && r.action == "Block" && r.rate_limit_threshold >= 5 * var.apps[k].requests_per_minute && r.match_conditions[0].match_values == tolist([var.apps[k].host])]) == 1])
    error_message = "Each application's policy refuses a flood counted across every client, well above its per-client limit (NE-2.5.2)."
  }
  assert {
    condition     = azurerm_application_gateway.edge.autoscale_configuration[0].max_capacity == yamldecode(file("../../network/ddos.yaml")).edge.max_capacity
    error_message = "The gateway scales to the headroom infra/network/ddos.yaml records."
  }
}
