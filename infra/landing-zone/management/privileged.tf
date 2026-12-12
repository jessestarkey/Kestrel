# Just-in-time activation for Azure roles at the KESTREL management group. ID-4.3.2 to
# ID-4.3.4.
#
# Built from ../../identity/privileged.yaml, so every subscription beneath inherits it.
# Owner and User Access Administrator are Tier 0: one hour, with another Tier 0
# administrator's approval. Contributor is Tier 1: four hours. Every activation needs a
# justification, a fresh certificate sign-in, and a ticket number citing its change or
# incident record, and every assignment expires.

locals {
  priv = yamldecode(file("${path.module}/../../identity/privileged.yaml"))
}

resource "azurerm_role_management_policy" "management_group" {
  for_each           = { for r in local.priv.azure_roles : r.role => r }
  scope              = var.management_group_id
  role_definition_id = "${var.management_group_id}/providers/Microsoft.Authorization/roleDefinitions/${each.value.id}"

  activation_rules {
    maximum_duration                   = local.priv.tiers[each.value.tier].max_activation
    require_justification              = local.priv.activation.require_justification
    require_multifactor_authentication = local.priv.activation.require_multifactor_authentication
    require_ticket_info                = local.priv.activation.require_ticket_info
    require_approval                   = local.priv.tiers[each.value.tier].require_approval

    dynamic "approval_stage" {
      for_each = local.priv.tiers[each.value.tier].require_approval ? [var.tier0_approver_group_object_id] : []
      content {
        primary_approver {
          object_id = approval_stage.value
          type      = "Group"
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
