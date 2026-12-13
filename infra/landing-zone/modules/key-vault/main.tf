# One spoke's Key Vault Premium, the only place that spoke's workloads get keys and
# secrets from. DA-3.3.1, with the tier chosen under DA-3.3.2 and recorded in the KMP.
#
# The vault is reached only through a private endpoint in its own spoke, authorizes
# through Entra ID roles rather than access policies, and sends every operation to the
# security logging workspace. No person holds standing access. Tier 0 administrators
# are eligible for a key administrator role that can manage keys and secrets but cannot
# read a secret's value or use a key, which keeps administration apart from use (KMP,
# Section 5). Workloads are granted single keys or secrets, never the whole vault.

locals {
  vault_name = coalesce(var.vault_name, "kv-kestrel-${var.spoke_name}")
  priv       = yamldecode(file("${path.module}/../../../identity/privileged.yaml")).tiers.tier0
  tier0 = {
    max_activation = local.priv.max_activation
    eligible_days  = tonumber(trimsuffix(trimprefix(local.priv.eligible_expire_after, "P"), "D"))
  }
}

resource "azurerm_resource_group" "keys" {
  name     = "rg-${var.spoke_name}-keys"
  location = var.location
  tags     = var.tags
}

resource "azurerm_key_vault" "this" {
  name                          = local.vault_name
  location                      = var.location
  resource_group_name           = azurerm_resource_group.keys.name
  tenant_id                     = var.tenant_id
  sku_name                      = "premium"
  rbac_authorization_enabled    = true
  public_network_access_enabled = false
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  tags                          = var.tags

  network_acls {
    default_action = "Deny"
    bypass         = "None"
  }

  lifecycle {
    precondition {
      condition     = length(local.vault_name) <= 24
      error_message = "Vault names are limited to 24 characters."
    }
  }
}

resource "azurerm_private_endpoint" "vault" {
  name                = "pe-${local.vault_name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.keys.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = local.vault_name
    private_connection_resource_id = azurerm_key_vault.this.id
    subresource_names              = ["vault"]
    is_manual_connection           = false
  }

  # A fixed address, so the NSG can name the vault apart from the subnet's other
  # endpoints. Key Vault's one member is named default: confirm it when the first vault
  # takes its address. DA-3.11.1.
  ip_configuration {
    name               = "vault"
    private_ip_address = var.private_ip_address
    subresource_name   = "vault"
    member_name        = "default"
  }

  private_dns_zone_group {
    name                 = "vault"
    private_dns_zone_ids = [var.vault_private_dns_zone_id]
  }
}

resource "azurerm_monitor_diagnostic_setting" "vault" {
  name                       = "to-security-logging"
  target_resource_id         = azurerm_key_vault.this.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category_group = "allLogs"
  }
}

# Manages keys and secrets without reading a secret's value or using a key.
resource "azurerm_role_definition" "key_admin" {
  name        = "KESTREL Key Administrator (${var.spoke_name})"
  scope       = azurerm_key_vault.this.id
  description = "Creates, imports, rotates, and sets policy on keys and secrets. Cannot read secret values or perform cryptographic operations."

  permissions {
    actions = ["Microsoft.KeyVault/vaults/read"]
    data_actions = [
      "Microsoft.KeyVault/vaults/keys/read",
      "Microsoft.KeyVault/vaults/keys/write",
      "Microsoft.KeyVault/vaults/keys/create/action",
      "Microsoft.KeyVault/vaults/keys/import/action",
      "Microsoft.KeyVault/vaults/keys/rotate/action",
      "Microsoft.KeyVault/vaults/keys/delete",
      "Microsoft.KeyVault/vaults/keys/recover/action",
      "Microsoft.KeyVault/vaults/keyrotationpolicies/read",
      "Microsoft.KeyVault/vaults/keyrotationpolicies/write",
      "Microsoft.KeyVault/vaults/secrets/readMetadata/action",
      "Microsoft.KeyVault/vaults/secrets/setSecret/action",
      "Microsoft.KeyVault/vaults/secrets/delete",
      "Microsoft.KeyVault/vaults/secrets/recover/action",
    ]
  }

  assignable_scopes = [azurerm_key_vault.this.id]
}

# Tier 0 administrators are eligible only, and activate just in time through PIM. The
# eligibility lapses after 90 days unless the quarterly privileged access review renews
# it, as infra/identity/privileged.yaml sets. DA-3.10.2.
resource "azurerm_pim_eligible_role_assignment" "tier0" {
  scope              = azurerm_key_vault.this.id
  role_definition_id = azurerm_role_definition.key_admin.role_definition_resource_id
  principal_id       = var.tier0_admin_group_object_id
  justification      = "Tier 0 key administration for ${var.spoke_name}, under the KMP"

  schedule {
    expiration {
      duration_days = local.tier0.eligible_days
    }
  }
}

# Activating the key administrator role is Tier 0: one hour, with another Tier 0
# administrator's approval, a justification, a fresh certificate sign-in, and a ticket
# number citing its change or incident record.
resource "azurerm_role_management_policy" "key_admin" {
  scope              = azurerm_key_vault.this.id
  role_definition_id = azurerm_role_definition.key_admin.role_definition_resource_id

  activation_rules {
    maximum_duration                   = local.tier0.max_activation
    require_justification              = true
    require_multifactor_authentication = true
    require_ticket_info                = true
    require_approval                   = true

    approval_stage {
      primary_approver {
        object_id = var.tier0_admin_group_object_id
        type      = "Group"
      }
    }
  }

  eligible_assignment_rules {
    expiration_required = true
    expire_after        = "P${local.tier0.eligible_days}D"
  }

  active_assignment_rules {
    expiration_required = true
    expire_after        = "P15D"
  }
}

# Keys the vault generates in its HSMs, such as the pipeline's signing keys. Customer-
# managed keys for data are generated in the nShield HSMs and imported (KMP, Section 3),
# so they do not appear here.
resource "azurerm_key_vault_key" "generated" {
  for_each     = var.generated_keys
  name         = each.key
  key_vault_id = azurerm_key_vault.this.id
  key_type     = each.value.type
  key_size     = each.value.type == "RSA-HSM" ? each.value.size : null
  curve        = each.value.type == "EC-HSM" ? "P-384" : null
  key_opts     = each.value.operations

  rotation_policy {
    expire_after         = "P${each.value.rotate_days + 30}D"
    notify_before_expiry = "P30D"

    automatic {
      time_after_creation = "P${each.value.rotate_days}D"
    }
  }
}

# Each workload identity gets one key or one secret, by name.
resource "azurerm_role_assignment" "workload" {
  for_each             = var.workload_grants
  scope                = "${azurerm_key_vault.this.id}/${each.value.object_kind}s/${each.value.object_name}"
  role_definition_name = each.value.role
  principal_id         = each.value.principal_id
  principal_type       = "ServicePrincipal"
}

