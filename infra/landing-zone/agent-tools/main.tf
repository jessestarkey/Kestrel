# The mission-planning agent's tool sandboxes, in Mission Team 2 Prod. AI-8.7.3, from
# infra/agent-tools/contracts.yaml.
#
# Each tool class runs in its own container group in the agent-tools subnet, with a
# private address only. Container Instances runs every group in its own hypervisor-
# isolated sandbox, so one tool's compromise does not reach another's memory or kernel.
# Each group runs under its own managed identity, which its store grants alone, and the
# subnet's rules reach only the spoke's private endpoints. The executor in each image
# runs every call as a fresh process in a scratch directory it deletes afterward, and
# refuses any request the planning tool gateway did not sign (AI-8.7.4). Each group's
# data is encrypted under Mission Team 2 Prod's cmk-data key, which a separate identity
# unwraps.

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.subscription_id
}

locals {
  contracts = yamldecode(file("${path.module}/../../agent-tools/contracts.yaml"))
  tools     = local.contracts.tools
}

resource "azurerm_resource_group" "tools" {
  name     = "rg-mt2-prod-agent-tools"
  location = var.location
  tags     = var.tags
}

# Each tool class's own identity. A store grants it read, or for the draft writer write,
# under the data access policy, so a call reaches only its own class's store.
resource "azurerm_user_assigned_identity" "tool" {
  for_each            = local.tools
  name                = each.value.identity
  location            = var.location
  resource_group_name = azurerm_resource_group.tools.name
  tags                = var.tags
}

# The identity the container groups unwrap their key with, which no tool process holds.
resource "azurerm_user_assigned_identity" "key" {
  name                = "id-mt2-agent-tools-cmk"
  location            = var.location
  resource_group_name = azurerm_resource_group.tools.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "key" {
  scope                = "${var.key_vault_id}/keys/cmk-data"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.key.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_container_group" "tool" {
  for_each                            = local.tools
  name                                = "ci-mt2-tool-${each.key}"
  location                            = var.location
  resource_group_name                 = azurerm_resource_group.tools.name
  os_type                             = "Linux"
  sku                                 = "Standard"
  ip_address_type                     = "Private"
  subnet_ids                          = [var.agent_tools_subnet_id]
  restart_policy                      = "Always"
  key_vault_key_id                    = var.key_vault_key_id
  key_vault_user_assigned_identity_id = azurerm_user_assigned_identity.key.id
  tags                                = var.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.tool[each.key].id, azurerm_user_assigned_identity.key.id]
  }

  # Images come from Artifactory over F5, pulled with a read-only token the pipeline reads
  # from the spoke's vault.
  image_registry_credential {
    server   = var.registry_server
    username = var.registry_username
    password = var.registry_password
  }

  container {
    name   = each.key
    image  = "${var.registry_server}/mission-team-2/planning-tool-${each.key}:${var.tool_release}"
    cpu    = each.value.cpu
    memory = each.value.memory_gb

    ports {
      port     = 443
      protocol = "TCP"
    }

    # The executor reads its limits from these, and each call's process inherits them.
    environment_variables = {
      KESTREL_TOOL                = each.key
      KESTREL_TOOL_TIMEOUT        = tostring(each.value.timeout_seconds)
      KESTREL_TOOL_SCRATCH_MB     = tostring(each.value.scratch_mb)
      KESTREL_TOOL_MAX_RESPONSE   = tostring(each.value.max_response_bytes)
      KESTREL_BINDING_KEY_VERSION = var.binding_key_version
    }
  }

  depends_on = [azurerm_role_assignment.key]
}
