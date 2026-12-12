# The landing zone pipeline's access. DI-2.1.1, under CMP Section 1.
#
# The runner-landing-zone identity builds every pipeline root in ../deploy.yaml. It gets
# Contributor at the management group, and Role Based Access Control Administrator there
# under a condition that lets it add or remove only assignments of deploy.yaml's delegate
# roles. It can wire a resource's data-plane access but cannot grant Owner, User Access
# Administrator, itself, or any other broader role. It also reads and writes the pipeline
# roots' state, and nothing in the Tier 0 state account. This root is applied by a Tier 0
# administrator, so the runner can never change its own access.

locals {
  deploy         = yamldecode(file("${path.module}/../deploy.yaml"))
  delegate_guids = join(", ", sort(values(local.deploy.delegate_roles)))
  # Microsoft's documented form for constraining role assignment management by role.
  delegate_condition = <<-EOT
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/write'})
     )
     OR
     (
      @Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.delegate_guids}}
     )
    )
    AND
    (
     (
      !(ActionMatches{'Microsoft.Authorization/roleAssignments/delete'})
     )
     OR
     (
      @Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {${local.delegate_guids}}
     )
    )
  EOT
  state_scope        = "/subscriptions/${var.platform_prod_subscription_id}/resourceGroups/${local.deploy.backend.pipeline.resource_group}/providers/Microsoft.Storage/storageAccounts/${local.deploy.backend.pipeline.storage_account}"
}

resource "azurerm_role_assignment" "landing_zone_contributor" {
  scope                = var.management_group_id
  role_definition_name = "Contributor"
  principal_id         = var.landing_zone_runner_principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "landing_zone_delegate" {
  scope                = var.management_group_id
  role_definition_name = "Role Based Access Control Administrator"
  principal_id         = var.landing_zone_runner_principal_id
  principal_type       = "ServicePrincipal"
  condition            = local.delegate_condition
  condition_version    = "2.0"
}

resource "azurerm_role_assignment" "landing_zone_state" {
  scope                = local.state_scope
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = var.landing_zone_runner_principal_id
  principal_type       = "ServicePrincipal"
}
