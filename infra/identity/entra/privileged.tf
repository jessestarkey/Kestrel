# Just-in-time activation for KESTREL's role-assignable groups. ID-4.3.2 to ID-4.3.4.
#
# Built from ../privileged.yaml. Membership of each administrative group is eligible only,
# for at most 90 days, and is activated through PIM for Groups for the tier's window,
# with a justification, a fresh certificate sign-in, and a ticket number citing its
# change or incident record. A Tier 0 activation needs another Tier 0 administrator's
# approval. Each window ends on its own, with no one acting.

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
    require_ticket_info                = local.priv.activation.require_ticket_info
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

# Each administrative tier's accounts may sign in only from that tier's administrative
# device: Tier 0 from a privileged access workstation, Tier 1 from the platform VDI pool.
# The policy blocks every device its filter does not exclude. ID-4.2.2 and ID-4.2.3.
resource "azuread_conditional_access_policy" "admin_origin" {
  for_each     = { for k, t in local.priv.tier_model : k => t if t.admin_device != "none" }
  display_name = "KESTREL ${each.key} administrators only from ${each.value.admin_device}"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = ["All"]
    }
    users {
      included_groups = [var.tier_account_groups[each.value.account_group]]
      excluded_groups = [local.break_glass_id]
    }
    devices {
      filter {
        mode = "exclude"
        rule = local.priv.admin_devices[each.value.admin_device].rule
      }
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}
