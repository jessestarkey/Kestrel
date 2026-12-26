# The AI gateway: API Management in ML Prod's apim subnet, in front of every model
# endpoint. AI-8.2.1 and AI-8.2.2, from infra/network/ai-gateway.yaml, with the kill
# switches and agent containment of AI-8.14.2 and AI-8.14.3 from tools/ai/kill-switch.yaml.
#
# The instance is injected in internal mode, so it has no public endpoint, and the hub
# firewall admits callers in other spokes only to it. The gateway policy validates each
# caller's Entra token, names the principal from the register, and refuses a principal
# the register does not admit to the API, or one that is blocked. Each API's policy then
# applies its caller class's limits, counted per principal and, for a class that serves
# people, per signed-in user. Gateway logs go to the security workspace in
# resource-specific mode, which exports them to Splunk's edge index with the DMZ
# gateway's (DE-2.4.2).

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.subscription_id
}

locals {
  reg = yamldecode(file("${path.module}/../../network/ai-gateway.yaml"))

  # Every class with the same shape, so a class with no per-user limit carries null.
  classes = { for name, c in local.reg.classes : name => {
    per_workload = c.per_workload
    per_user     = lookup(c, "per_user", null)
  } }

  # Each principal's class and the APIs it may call, keyed by principal.
  principals = { for c in local.reg.callers : c.principal => c }

  # C# dictionary entries for the gateway policy: application ID to principal, principal
  # to class, and principal to its APIs.
  caller_map = join(", ", [for p, id in var.caller_app_ids : "{ \"${id}\", \"${p}\" }"])
  class_map  = join(", ", [for p, c in local.principals : "{ \"${p}\", \"${c.class}\" }"])
  api_map    = join(", ", [for p, c in local.principals : "{ \"${p}\", \"${join(",", c.apis)}\" }"])
  # Each principal's owning team, from the application inventory, so the logs correlate
  # a team's principals as one (AI-8.2.2).
  apps      = yamldecode(file("${path.module}/../../inventory/applications.yaml")).applications
  owner_map = join(", ", [for p, c in local.principals : "{ \"${p}\", \"${local.apps[c.application].owner}\" }"])
  per_user  = join(",", [for name, c in local.classes : name if c.per_user != null])

  # The classes whose principals call each API, so each API's policy carries only those.
  api_classes = { for api, a in local.reg.apis : api => {
    for name, c in local.classes : name => c
    if contains([for p in local.reg.callers : p.class if contains(p.apis, api)], name)
  } }

  blocked = [for b in local.reg.blocking.blocked : b.principal]

  # AI-8.14.2 and AI-8.14.3. The kill switches and agent containment levels, from the
  # rollback and kill-switch register. Each is a named value the owning team flips, and
  # each API's policy reads them as C# dictionary entries resolved at run time.
  ks          = yamldecode(file("${path.module}/../../../tools/ai/kill-switch.yaml"))
  switches    = concat([for a in keys(local.reg.apis) : "kill-${a}"], [for p in keys(local.principals) : "kill-${p}"])
  contained   = [for a in local.ks.containment.agents : "contain-${a}"]
  kill_map    = join(", ", [for p in keys(local.principals) : "{ \"${p}\", \"{{kill-${p}}}\" }"])
  contain_map = join(", ", [for a in local.ks.containment.agents : "{ \"${a}\", \"{{contain-${a}}}\" }"])
  # Every API's input block with the same shape, so an API with no text limit carries
  # null (AI-8.5.2).
  inputs = { for api, a in local.reg.apis : api => {
    content_types    = a.input.content_types
    max_body_bytes   = a.input.max_body_bytes
    max_depth        = a.input.max_depth
    max_prompt_chars = lookup(a.input, "max_prompt_chars", null)
  } }

  # AI-8.6.1, AI-8.6.2, and AI-8.8.1. The output guard, which screens each generative
  # API's requests for personal information on the way in and its responses on the way
  # out, from infra/model-serving/outputs.yaml and tools/privacy/inference.yaml. A
  # principal is screened on the way in when any of its inputs scans a field.
  outputs   = yamldecode(file("${path.module}/../../model-serving/outputs.yaml"))
  inference = yamldecode(file("${path.module}/../../../tools/privacy/inference.yaml"))
  guard = {
    url     = local.outputs.guard.service
    output  = local.outputs.guard.paths.output
    redact  = local.outputs.guard.paths.redact
    timeout = local.outputs.guard.timeout_seconds
  }
  pii_callers = join(",", [for p in local.inference.principals : p.principal if length(flatten([for i in p.inputs : i.scan])) > 0])
  safe = { for api, c in local.outputs.contracts : api => {
    status = c.safe_default.status
    header = c.safe_default.header
    body   = jsonencode(c.safe_default.body)
  } }

  # AI-8.6.3. The participation attribute every response carries, from
  # tools/ai/participation.yaml. A third-party model's version is the one its record
  # pins, and a first-party model's comes from the version header its transformer sets.
  part     = yamldecode(file("${path.module}/../../../tools/ai/participation.yaml"))
  models   = yamldecode(file("${path.module}/../../inventory/applications.yaml")).models
  role_map = join(", ", [for p in local.part.products : "{ \"${p.principal}\", \"${p.role}\" }"])
  # AI-8.9.1. The content filter, from infra/model-serving/content-filters.yaml. Each
  # chat principal's provider configuration goes in the x-policy-id header, and every
  # chat request passes the guard's filter path before personal information screening.
  cf = yamldecode(file("${path.module}/../../model-serving/content-filters.yaml"))
  filter = {
    path       = local.outputs.guard.paths.filter
    header     = local.cf.header
    policy_map = join(", ", [for p, c in local.cf.principals : "{ \"${p}\", \"${c.policy}\" }"])
  }
  part_model = { for api, a in local.reg.apis : api => {
    model   = try(local.models[a.model].model, a.model)
    version = try(local.models[a.model].version, null)
  } }
}

resource "azurerm_resource_group" "gateway" {
  name     = "rg-ml-prod-ai-gateway"
  location = var.location
  tags     = var.tags
}

resource "azurerm_api_management" "gateway" {
  name                          = local.reg.gateway.name
  location                      = var.location
  resource_group_name           = azurerm_resource_group.gateway.name
  publisher_name                = "KESTREL ML Team"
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

  # TLS 1.2 and later only, on both sides, with no legacy protocols or ciphers, as the
  # DMZ gateway sets.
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

  lifecycle {
    precondition {
      condition     = length(setsubtract(keys(local.principals), keys(var.caller_app_ids))) == 0 && length(setsubtract(keys(var.caller_app_ids), keys(local.principals))) == 0
      error_message = "Every principal the register admits has an application ID, and no other ID is admitted."
    }
  }
}

# The durable block list, which a reviewed change edits under the CMP. AI-8.2.2.
resource "azurerm_api_management_named_value" "blocked" {
  name                = "blocked-callers"
  resource_group_name = azurerm_resource_group.gateway.name
  api_management_name = azurerm_api_management.gateway.name
  display_name        = "blocked-callers"
  value               = length(local.blocked) > 0 ? join(",", local.blocked) : "none"
}

# The kill switches, off when created. A switch is the owning team's to flip at run time,
# so the apply never resets one. AI-8.14.2.
resource "azurerm_api_management_named_value" "switch" {
  for_each            = toset(local.switches)
  name                = each.key
  resource_group_name = azurerm_resource_group.gateway.name
  api_management_name = azurerm_api_management.gateway.name
  display_name        = each.key
  value               = "off"

  lifecycle {
    ignore_changes = [value]
    precondition {
      condition     = toset(keys(local.ks.switches.apis)) == toset(keys(local.reg.apis)) && toset(keys(local.ks.switches.principals)) == toset(keys(local.principals))
      error_message = "Every model API and every admitted principal has a kill switch in tools/ai/kill-switch.yaml, and no other does."
    }
  }
}

# Each agent's containment level, none when created, and likewise the owning team's to
# set. AI-8.14.3.
resource "azurerm_api_management_named_value" "containment" {
  for_each            = toset(local.contained)
  name                = each.key
  resource_group_name = azurerm_resource_group.gateway.name
  api_management_name = azurerm_api_management.gateway.name
  display_name        = each.key
  value               = "none"

  lifecycle {
    ignore_changes = [value]
    precondition {
      condition     = alltrue([for a in local.ks.containment.agents : try(local.principals[a].class, "") == "agent"])
      error_message = "Containment levels are for principals of the agent class."
    }
  }
}

resource "azurerm_api_management_policy" "gateway" {
  api_management_id = azurerm_api_management.gateway.id
  xml_content = templatefile("${path.module}/policies/global.xml.tftpl", {
    tenant_id      = var.tenant_id
    audience       = var.gateway_audience
    client_ids     = sort(values(var.caller_app_ids))
    caller_header  = local.reg.gateway.caller_header
    user_header    = local.reg.gateway.user_header
    caller_map     = local.caller_map
    class_map      = local.class_map
    api_map        = local.api_map
    owner_map      = local.owner_map
    per_user       = local.per_user
    concurrency    = { for name, c in local.classes : name => c.per_workload.concurrency }
    refusals       = local.reg.blocking.automatic.refusals
    window_seconds = local.reg.blocking.automatic.window_seconds
    block_seconds  = local.reg.blocking.automatic.block_seconds
  })

  depends_on = [azurerm_api_management_named_value.blocked]
}

resource "azurerm_api_management_api" "model" {
  for_each              = local.reg.apis
  name                  = each.key
  resource_group_name   = azurerm_resource_group.gateway.name
  api_management_name   = azurerm_api_management.gateway.name
  revision              = "1"
  display_name          = each.key
  path                  = each.value.path
  protocols             = ["https"]
  service_url           = each.value.backend
  subscription_required = false
}

resource "azurerm_api_management_api_policy" "model" {
  for_each            = local.reg.apis
  api_name            = azurerm_api_management_api.model[each.key].name
  api_management_name = azurerm_api_management.gateway.name
  resource_group_name = azurerm_resource_group.gateway.name
  xml_content = templatefile("${path.module}/policies/model.xml.tftpl", {
    api         = each.key
    unit        = each.value.unit
    classes     = local.api_classes[each.key]
    user_header = local.reg.gateway.user_header
    kill_map    = local.kill_map
    contain_map = local.contain_map
    safe_status = local.ks.switches.safe_mode_status
    safe_header = local.ks.switches.safe_mode_header
    faults      = local.ks.switches.automatic
    contained   = local.ks.containment.rate_limited_calls_per_minute
    input       = local.inputs[each.key]
    rules       = local.reg.input_rules
    schema_id   = azurerm_api_management_global_schema.input[each.key].schema_id
    extraction  = contains(local.reg.extraction.apis, each.key) ? local.reg.extraction : null
    guard       = each.value.unit == "tokens" ? local.guard : null
    filter      = each.value.catalog_id == "azure-openai-chat" ? local.filter : null
    pii_callers = local.pii_callers
    safe        = local.safe[each.key]
    part_header = local.part.header
    part_model  = local.part_model[each.key]
    role_map    = local.role_map
  })

  depends_on = [azurerm_api_management_named_value.switch, azurerm_api_management_named_value.containment]
}

# AI-8.5.1. Each API's input schema, published so its policy validates every request
# against it. A schema change is a reviewed change to this root, made with the model
# version it describes.
resource "azurerm_api_management_global_schema" "input" {
  for_each            = local.reg.apis
  schema_id           = "${each.key}-input"
  api_management_name = azurerm_api_management.gateway.name
  resource_group_name = azurerm_resource_group.gateway.name
  type                = "json"
  description         = "The request body ${each.key} admits, from infra/landing-zone/ai-gateway/schemas"
  value               = file("${path.module}/schemas/${each.value.input.schema}")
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

# Every call is logged with the principal and user the gateway resolved, and every
# refusal with its reason, so abuse is followed per caller. Sampling stays at 100 percent
# so no refused call is dropped. No body is logged, since prompts carry report
# excerpts. DE-2.4.2 and AI-8.2.2.
resource "azurerm_api_management_diagnostic" "azure_monitor" {
  identifier               = "azuremonitor"
  resource_group_name      = azurerm_resource_group.gateway.name
  api_management_name      = azurerm_api_management.gateway.name
  api_management_logger_id = "${azurerm_api_management.gateway.id}/loggers/azuremonitor"
  sampling_percentage      = 100
  always_log_errors        = true
  log_client_ip            = true
  verbosity                = "information"

  frontend_request {
    body_bytes = 0
  }

  backend_request {
    body_bytes     = 0
    headers_to_log = [local.reg.gateway.caller_header, local.reg.gateway.user_header]
  }
}
