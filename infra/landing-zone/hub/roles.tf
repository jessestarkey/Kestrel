# The hub's share of the privileged role baseline. ID-4.1.1 and ID-4.1.3.
#
# Built from ../../identity/roles.yaml. The Platform Team's cloud administrators are made
# eligible for their roles on the hub subscription, activated through PIM for Azure
# resources and lapsing with the tier's eligibility.

locals {
  roles      = yamldecode(file("${path.module}/../../identity/roles.yaml"))
  priv_tiers = yamldecode(file("${path.module}/../../identity/privileged.yaml")).tiers
  azure_ids  = { for r in local.roles.platform_roles.azure : "azure/${r.role}" => r.id if r.adopted }
  hub_grants = merge([
    for g in local.roles.groups : {
      for r in g.roles : "${g.group}|${r}" => { principal = g.object_id, tier = g.tier, id = local.azure_ids[r] }
      if contains(g.surfaces, "hub") && contains(keys(local.azure_ids), r)
    }
  ]...)
}

resource "azurerm_pim_eligible_role_assignment" "hub" {
  for_each           = local.hub_grants
  scope              = "/subscriptions/${var.subscription_id}"
  role_definition_id = "/subscriptions/${var.subscription_id}/providers/Microsoft.Authorization/roleDefinitions/${each.value.id}"
  principal_id       = each.value.principal
  justification      = "KESTREL privileged role baseline, AMP Section 5"

  schedule {
    expiration {
      duration_days = tonumber(regex("P([0-9]+)D", local.priv_tiers[each.value.tier].eligible_expire_after)[0])
    }
  }
}
