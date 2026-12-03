# Just-in-time activation for KESTREL's role-assignable groups. ID-4.3.2 to ID-4.3.4.
#
# Built from ../privileged.yaml. Membership of each administrative group is eligible only,
# for at most 90 days, and is activated through PIM for Groups for the tier's window,
# with a justification and a fresh certificate sign-in. A Tier 0 activation needs another
# Tier 0 administrator's approval. Each window ends on its own, with no one acting.

locals {
  priv = yamldecode(file("${path.module}/../privileged.yaml"))
}

resource "azuread_group_role_management_policy" "admins" {
  for_each = { for g in local.priv.entra_groups : g.group => g }
  group_id = azuread_group.admins[each.key].object_id
  role_id  = "member"

  activation_rules {
    maximum_duration                   = local.priv.tiers[each.value.tier].max_activation
    require_justification              = local.priv.activation.require_justification
    require_multifactor_authentication = local.priv.activation.require_multifactor_authentication
    require_approval                   = local.priv.tiers[each.value.tier].require_approval

    dynamic "approval_stage" {
      for_each = local.priv.tiers[each.value.tier].require_approval ? [each.value.approvers] : []
      content {
        primary_approver {
          object_id = azuread_group.admins[approval_stage.value].object_id
          type      = "groupMembers"
        }
      }
    }
  }

  eligible_assignment_rules {
    expiration_required = true
    expire_after        = local.priv.tiers[each.value.tier].eligible_expire_after
  }

  active_assignment_rules {
    expiration_required                = true
    expire_after                       = local.priv.tiers[each.value.tier].active_expire_after
    require_justification              = true
    require_multifactor_authentication = true
  }
}
