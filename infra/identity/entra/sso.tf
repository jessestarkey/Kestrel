# Single sign-on for KESTREL's cloud applications. ID-2.3.2 and ID-2.3.3, from
# ../sso.yaml under AMP Section 8.
#
# Each Entra entry gets an application and its service principal. The application trusts
# only this tenant, uses the authorization code flow with no implicit grant, and lists
# its exact redirect URIs. Browser applications register their URIs as single-page
# redirects, which makes Entra ID refuse a code exchange without PKCE. Only the bundles
# the register names are assigned, and no one else receives a token for the application.
# Administrative consoles never share the user session: Conditional Access asks for a
# fresh certificate sign-in at each visit.

locals {
  sso        = yamldecode(file("${path.module}/../sso.yaml"))
  sso_entra  = { for k, a in local.sso.applications : k => a if a.idp == "entra" }
  sso_admins = [for k, a in local.sso_entra : k if local.sso.session_classes[a.session].shared_session == false]
  sso_assignments = { for x in flatten([
    for k, a in local.sso_entra : [
      for b in try(a.bundles, []) : [
        for i, g in var.sso_bundle_groups[b] : { key = "${k}|${b}|${i}", app = k, group = g }
      ]
    ]
  ]) : x.key => x }
}

variable "sso_bundle_groups" {
  description = "Each entitlement bundle's Active Directory group or groups, synchronized to Entra ID, by bundle ID in ../entitlements.yaml. ID-2.3.2."
  type        = map(list(string))

  validation {
    condition = alltrue(flatten([
      for k, a in yamldecode(file("${path.module}/../sso.yaml")).applications : [
        for b in try(a.bundles, []) : contains(keys(var.sso_bundle_groups), b)
      ] if a.idp == "entra"
    ]))
    error_message = "Every bundle an Entra application names needs its group IDs."
  }
}

resource "azuread_application" "sso" {
  for_each                       = local.sso_entra
  display_name                   = "KESTREL ${each.key}"
  sign_in_audience               = local.sso.identity_providers.entra.sign_in_audience
  fallback_public_client_enabled = false
  prevent_duplicate_names        = true
  group_membership_claims        = ["SecurityGroup"]

  api {
    requested_access_token_version = 2
  }

  web {
    redirect_uris = each.value.client == "confidential" ? each.value.redirect_uris : []

    implicit_grant {
      access_token_issuance_enabled = local.sso.protocol_profile.oidc.implicit_grant
      id_token_issuance_enabled     = local.sso.protocol_profile.oidc.implicit_grant
    }
  }

  single_page_application {
    redirect_uris = each.value.client == "spa" ? each.value.redirect_uris : []
  }
}

resource "azuread_service_principal" "sso" {
  for_each                      = local.sso_entra
  client_id                     = azuread_application.sso[each.key].client_id
  app_role_assignment_required  = true
  preferred_single_sign_on_mode = each.value.protocol

  feature_tags {
    enterprise = true
  }
}

# The default access role, which Entra ID uses when an application defines no roles.
resource "azuread_app_role_assignment" "sso" {
  for_each            = local.sso_assignments
  app_role_id         = "00000000-0000-0000-0000-000000000000"
  principal_object_id = each.value.group
  resource_object_id  = azuread_service_principal.sso[each.value.app].object_id
}

# Microsoft's own administrative portals. Microsoft advises a time-based frequency for the
# Azure portal and the Entra admin center rather than every time, so an administrator
# signs in again each hour, the Tier 0 activation window. PIM asks for a fresh sign-in at
# every activation as well (privileged.tf).
resource "azuread_conditional_access_policy" "admin_portals" {
  display_name = "KESTREL sign in again hourly to Microsoft admin portals"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = ["MicrosoftAdminPortals"]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [azuread_group.break_glass.object_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["mfa"]
  }

  session_controls {
    sign_in_frequency        = 1
    sign_in_frequency_period = "hours"
    persistent_browser_mode  = "never"
  }
}

# KESTREL's own administrative consoles in the cloud, when there are any, ask for a fresh
# sign-in every time. Today every administrative console federates with AD FS instead.
resource "azuread_conditional_access_policy" "admin_consoles" {
  count        = length(local.sso_admins) > 0 ? 1 : 0
  display_name = "KESTREL reauthenticate to administrative consoles every time"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = [for k in local.sso_admins : azuread_application.sso[k].client_id]
    }
    users {
      included_users  = ["All"]
      excluded_groups = [azuread_group.break_glass.object_id]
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

output "sso_applications" {
  description = "Each federated application's client ID, for its own OIDC settings."
  value       = { for k, a in azuread_application.sso : k => a.client_id }
}
