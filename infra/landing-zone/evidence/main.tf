# The program evidence repository, in Platform Prod. CO-1.3.2.
#
# Every record an activity files, every continuous monitoring result, and every process
# record the teams produce lands in one container. A locked time-based retention policy
# keeps each artifact from being changed or deleted for three years, the longest floor
# in infra/policy/evidence-retention.yaml. Versioning keeps a record that legitimately
# changes, such as a POA&M status history, as a new version beside the old one. After the
# floor, an artifact is removed only by a recorded disposition decision.
#
# The Platform Team administers the account. The Security Team may add and read
# artifacts but not delete them, and the SCA may only read them. Nothing signs in with a
# shared key, and the account is reached only through its private endpoint.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

resource "azurerm_resource_group" "evidence" {
  name     = "rg-plat-prod-evidence"
  location = var.location
  tags     = var.tags
}

# The account's identity, which may use only the evidence key.
resource "azurerm_user_assigned_identity" "evidence" {
  name                = "id-kestrel-evidence"
  location            = var.location
  resource_group_name = azurerm_resource_group.evidence.name
  tags                = var.tags
}

resource "azurerm_role_assignment" "evidence_key" {
  scope                = "${var.key_vault_id}/keys/evidence"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_user_assigned_identity.evidence.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_storage_account" "evidence" {
  name                              = "stkestrelevidenceva"
  location                          = var.location
  resource_group_name               = azurerm_resource_group.evidence.name
  account_tier                      = "Standard"
  account_replication_type          = "GRS"
  min_tls_version                   = "TLS1_2"
  https_traffic_only_enabled        = true
  infrastructure_encryption_enabled = true
  shared_access_key_enabled         = false
  allow_nested_items_to_be_public   = false
  cross_tenant_replication_enabled  = false
  public_network_access_enabled     = false
  tags                              = var.tags

  # The account's own firewall denies everything, with no trusted service exception, so
  # the private endpoint is its only way in even if public access were turned on. NE-2.3.1.
  network_rules {
    default_action = "Deny"
    bypass         = ["None"]
  }

  # Versioning keeps every prior version of a record that changes. Soft delete is a
  # second guard Microsoft recommends before an immutability policy is applied.
  blob_properties {
    versioning_enabled  = true
    change_feed_enabled = true
    delete_retention_policy {
      days = 365
    }
    container_delete_retention_policy {
      days = 365
    }
  }

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.evidence.id]
  }

  customer_managed_key {
    key_vault_key_id          = "${trimsuffix(var.key_vault_uri, "/")}/keys/evidence"
    user_assigned_identity_id = azurerm_user_assigned_identity.evidence.id
  }

  depends_on = [azurerm_role_assignment.evidence_key]
}

resource "azurerm_storage_container" "evidence" {
  name                  = "evidence"
  storage_account_id    = azurerm_storage_account.evidence.id
  container_access_type = "private"
}

# Locked, so the period can be lengthened but never shortened or removed. Artifacts can
# be added and read, but not overwritten in place or deleted, until the period ends.
resource "azurerm_storage_container_immutability_policy" "evidence" {
  storage_container_resource_manager_id = azurerm_storage_container.evidence.id
  immutability_period_in_days           = var.immutability_period_in_days
  locked                                = true
  protected_append_writes_all_enabled   = false
  protected_append_writes_enabled       = false
}

# Add and read, with no delete. Storage Blob Data Contributor would also let its holder
# delete an artifact once its period ends, outside a recorded disposition.
resource "azurerm_role_definition" "appender" {
  name        = "KESTREL Evidence Appender"
  scope       = azurerm_storage_container.evidence.id
  description = "Add and read artifacts in the evidence repository, with no delete."

  permissions {
    actions = ["Microsoft.Storage/storageAccounts/blobServices/containers/read"]
    data_actions = [
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read",
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/write",
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action",
    ]
  }

  assignable_scopes = [azurerm_storage_container.evidence.id]
}

# Add and read for the Security Team, read only for the SCA, on this container alone.
resource "azurerm_role_assignment" "access" {
  for_each             = var.access
  scope                = azurerm_storage_container.evidence.id
  role_definition_id   = each.value.role == "append" ? azurerm_role_definition.appender.role_definition_resource_id : null
  role_definition_name = each.value.role == "read" ? "Storage Blob Data Reader" : null
  principal_id         = each.value.group_object_id
  principal_type       = "Group"
  description          = each.key
}

# The evidence filing job's runner and the release runner, whose collection job files each
# release's artifacts, from infra/identity/workloads.yaml. They are the only identities
# with an evidence grant. AP-5.11.1.
locals {
  filers = [for w in yamldecode(file("${path.module}/../../identity/workloads.yaml")).identities : w.name if contains(try(w.evidence_grants, []), "append")]
}

resource "azurerm_role_assignment" "filer" {
  for_each           = toset(local.filers)
  scope              = azurerm_storage_container.evidence.id
  role_definition_id = azurerm_role_definition.appender.role_definition_resource_id
  principal_id       = var.workload_principal_ids[each.key]
  principal_type     = "ServicePrincipal"
  description        = "From infra/identity/workloads.yaml"
}

resource "azurerm_private_endpoint" "evidence" {
  name                = "pe-stkestrelevidenceva"
  location            = var.location
  resource_group_name = azurerm_resource_group.evidence.name
  subnet_id           = var.private_endpoint_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "stkestrelevidenceva"
    private_connection_resource_id = azurerm_storage_account.evidence.id
    subresource_names              = ["blob"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "blob"
    private_dns_zone_ids = [var.blob_private_dns_zone_id]
  }
}

output "container_id" {
  value = azurerm_storage_container.evidence.id
}
