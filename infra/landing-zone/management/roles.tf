# The management group's share of the privileged role baseline. ID-4.1.1 and ID-4.1.3.
#
# Built from ../../identity/roles.yaml. Groups that reach the whole tenant get their
# Azure roles here, so every subscription beneath inherits them. A role that
# administers is only eligible, activated through PIM for Azure resources under the
# windows privileged.tf sets, and lapses with the tier's eligibility. Read roles are
# standing, since they change nothing.

locals {
  roles = yamldecode(file("${path.module}/../../identity/roles.yaml"))
  role_catalog = merge([
    for p in ["azure", "aks"] : { for r in local.roles.platform_roles[p] : "${p}/${r.role}" => r if r.adopted }
  ]...)
  tenant_grants = merge([
    for g in local.roles.groups : {
      for r in g.roles : "${g.group}|${r}" => {
        principal = g.object_id
        tier      = g.tier
        role      = local.role_catalog[r]
      } if contains(g.surfaces, "tenant") && contains(keys(local.role_catalog), r)
    }
  ]...)
}

resource "azurerm_pim_eligible_role_assignment" "tenant" {
  for_each           = { for k, v in local.tenant_grants : k => v if v.role.access == "admin" }
  scope              = var.management_group_id
  role_definition_id = "${var.management_group_id}/providers/Microsoft.Authorization/roleDefinitions/${each.value.role.id}"
  principal_id       = each.value.principal
  justification      = "KESTREL privileged role baseline, AMP Section 5"

  schedule {
    expiration {
      duration_days = tonumber(regex("P([0-9]+)D", local.priv.tiers[each.value.tier].eligible_expire_after)[0])
    }
  }
}

resource "azurerm_role_assignment" "tenant_read" {
  for_each           = { for k, v in local.tenant_grants : k => v if v.role.access == "read" }
  scope              = var.management_group_id
  role_definition_id = "${var.management_group_id}/providers/Microsoft.Authorization/roleDefinitions/${each.value.role.id}"
  principal_id       = each.value.principal
  principal_type     = "Group"
}
