# KESTREL's sign-in policy in Entra ID. ID-2.1.1, ID-2.1.2, ID-2.1.4, and ID-2.1.7.
#
# Built from ../authentication.yaml. Each population signs in only with its hardware
# certificate strength, restricted to the certificate policy OIDs its PKI asserts, and
# accepts the DoD notice and consent banner as a terms of use agreement before access.
# Legacy authentication, which cannot use a certificate, is blocked. Break-glass
# accounts are excluded from every policy, as AMP Section 11 requires.

locals {
  auth = yamldecode(file("${path.module}/../authentication.yaml"))
  # Each population with its own group gets its own policy, and the rest share the
  # all-users policy.
  grouped        = { for p in local.auth.populations : p.id => p if try(p.group, null) != null }
  default        = one([for p in local.auth.populations : p if try(p.group, null) == null])
  break_glass_id = azuread_group.break_glass.object_id
}

resource "azuread_authentication_strength_policy" "this" {
  for_each             = local.auth.strengths
  display_name         = each.value.display_name
  description          = each.value.description
  allowed_combinations = each.value.combinations
}

resource "azuread_authentication_strength_policy_x509_combination_configuration" "this" {
  for_each = { for k, s in local.auth.strengths : k => s if length(s.policy_oids) > 0 }
  # This resource takes the bare policy ID, where Conditional Access takes the full path.
  authentication_strength_policy_id = reverse(split("/", azuread_authentication_strength_policy.this[each.key].id))[0]
  applies_to_combinations           = ["x509CertificateMultiFactor"]
  allowed_policy_oids               = each.value.policy_oids
}

# Everyone not in a named population: DoD staff, performers, the CSSP, and testers.
resource "azuread_conditional_access_policy" "default" {
  display_name = "KESTREL require ${local.auth.strengths[local.default.strength].display_name}"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = concat([local.break_glass_id], [for p in local.grouped : var.sign_in_groups[p.group]])
    }
  }

  grant_controls {
    operator                          = "AND"
    authentication_strength_policy_id = azuread_authentication_strength_policy.this[local.default.strength].id
    terms_of_use                      = [var.notice_agreement_id]
  }

  # AMP Section 7's eight-hour session, ID-2.6.5, from ../sessions.yaml.
  session_controls {
    sign_in_frequency        = local.sessions.sign_in_frequency_hours
    sign_in_frequency_period = "hours"
    persistent_browser_mode  = local.sessions.persistent_browser
  }
}

resource "azuread_conditional_access_policy" "population" {
  for_each     = local.grouped
  display_name = "KESTREL require ${local.auth.strengths[each.value.strength].display_name}"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = ["All"]
    }
    users {
      included_groups = [var.sign_in_groups[each.value.group]]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator                          = "AND"
    authentication_strength_policy_id = azuread_authentication_strength_policy.this[each.value.strength].id
    terms_of_use                      = [var.notice_agreement_id]
  }

  # AMP Section 7's eight-hour session, ID-2.6.5, from ../sessions.yaml.
  session_controls {
    sign_in_frequency        = local.sessions.sign_in_frequency_hours
    sign_in_frequency_period = "hours"
    persistent_browser_mode  = local.sessions.persistent_browser
  }
}

resource "azuread_conditional_access_policy" "block_legacy" {
  display_name = "KESTREL block legacy authentication"
  state        = var.policy_state

  conditions {
    client_app_types = ["exchangeActiveSync", "other"]
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}

output "sign_in_policies" {
  description = "Each Conditional Access policy's name, for the sign-in log searches."
  value       = concat([azuread_conditional_access_policy.default.display_name], [for p in azuread_conditional_access_policy.population : p.display_name], [azuread_conditional_access_policy.block_legacy.display_name])
}

# Entra ID Protection's risk levels as sign-in conditions. ID-1.4.1, under AMP Section 7.
resource "azuread_conditional_access_policy" "block_user_risk" {
  display_name = "KESTREL block high-risk users"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    user_risk_levels = local.auth.risk.block_user_risk
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}

resource "azuread_conditional_access_policy" "block_sign_in_risk" {
  display_name = "KESTREL block high-risk sign-ins"
  state        = var.policy_state

  conditions {
    client_app_types    = ["all"]
    sign_in_risk_levels = local.auth.risk.block_sign_in_risk
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}

resource "azuread_conditional_access_policy" "reauthenticate_sign_in_risk" {
  display_name = "KESTREL reauthenticate risky sign-ins every time"
  state        = var.policy_state

  conditions {
    client_app_types    = ["all"]
    sign_in_risk_levels = local.auth.risk.reauthenticate_sign_in_risk
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  # Every user's certificate sign-in is multifactor, so it satisfies this control.
  grant_controls {
    operator          = "OR"
    built_in_controls = ["mfa"]
  }

  session_controls {
    sign_in_frequency_interval            = "everyTime"
    sign_in_frequency_authentication_type = "primaryAndSecondaryAuthentication"
  }
}

# A user whose risk rises to medium while a session runs signs in again with the
# certificate at the next token request. ID-2.6.2, under AMP Section 7.
resource "azuread_conditional_access_policy" "reauthenticate_user_risk" {
  display_name = "KESTREL reauthenticate medium-risk users every time"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    user_risk_levels = local.auth.risk.reauthenticate_user_risk
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["mfa"]
  }

  session_controls {
    sign_in_frequency_interval            = "everyTime"
    sign_in_frequency_authentication_type = "primaryAndSecondaryAuthentication"
  }
}

resource "azuread_conditional_access_policy" "block_device_code" {
  count        = local.auth.risk.block_device_code ? 1 : 0
  display_name = "KESTREL block device code sign-in"
  state        = var.policy_state

  conditions {
    client_app_types                     = ["all"]
    authentication_flow_transfer_methods = ["deviceCodeFlow"]
    applications {
      included_applications = ["All"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [local.break_glass_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}
