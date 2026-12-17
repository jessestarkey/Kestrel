# Adaptive, risk-based access for the parties whose devices KESTREL does not manage.
# ID-2.5.1, from ../adaptive-access.yaml under AMP Section 7.
#
# Conditional Access cannot read another organization's device compliance for a KESTREL
# account. Each party therefore sends its managed devices' KESTREL traffic through an
# egress that admits a device only while the party's posture check passes. These
# policies block the party's people from the proxy and the desktops from anywhere else.
# The risk policies in authentication.tf still apply to every sign-in on top of these.

locals {
  adaptive = yamldecode(file("${path.module}/../adaptive-access.yaml"))
  reach_apps = {
    proxy = [azuread_application.sso["pomerium"].client_id]
    vdi   = [for a in local.adaptive.vdi_app_ids : a.app_id]
  }
  party_titles = {
    performer    = "performer sessions only from the performer's managed egress"
    "parent-org" = "program office sessions only from the parent organization's managed egress"
  }
}

resource "azuread_named_location" "party_egress" {
  for_each     = local.adaptive.parties
  display_name = "KESTREL ${each.key} managed egress"

  ip {
    ip_ranges = each.value.egress_ranges
    trusted   = false
  }
}

resource "azuread_conditional_access_policy" "party_egress" {
  for_each     = local.adaptive.parties
  display_name = "KESTREL ${local.party_titles[each.key]}"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = flatten([for r in local.adaptive.reach[each.key] : local.reach_apps[r]])
    }
    users {
      included_groups = [var.sign_in_groups[each.value.group]]
      excluded_groups = [local.break_glass_id]
    }
    locations {
      included_locations = ["All"]
      excluded_locations = [azuread_named_location.party_egress[each.key].id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}
