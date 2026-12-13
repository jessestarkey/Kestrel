# KESTREL's two cloud break-glass accounts. ID-4.6.1 to ID-4.6.3, under AMP Section 11
# and ../break-glass.yaml.
#
# Both are cloud-only, so they work when Active Directory or synchronization has failed,
# and both hold Global Administrator permanently, the only accounts that do. They sit in
# a cloud-only group that every Conditional Access policy excludes, so a policy error
# cannot lock them out. One signs in with a FIDO2 key and the other with a certificate
# from the break-glass issuing authority, so one method failing does not lock out both.

locals {
  break_glass     = yamldecode(file("${path.module}/../break-glass.yaml"))
  cloud_set       = one([for s in local.break_glass.sets : s if s.id == "cloud"])
  cloud_accounts  = { for a in local.cloud_set.accounts : a.id => a }
  global_admin_id = one([for r in local.roles.platform_roles.entra : r.id if r.role == "Global Administrator"])
  fido2_accounts  = [for a in local.cloud_set.accounts : a.id if a.authenticator == "fido2"]
}

# Entra ID requires a password when it creates a user. This one is random, never shown,
# sealed, or used, and kept only in the encrypted state. The accounts sign in with
# their key or certificate.
resource "random_password" "break_glass" {
  for_each = local.cloud_accounts
  length   = 128
  special  = true
}

resource "azuread_user" "break_glass" {
  for_each                    = local.cloud_accounts
  user_principal_name         = each.value.upn
  display_name                = "KESTREL break-glass (${each.value.authenticator})"
  password                    = random_password.break_glass[each.key].result
  disable_password_expiration = true
  account_enabled             = true

  lifecycle {
    ignore_changes = [password]
  }
}

resource "azuread_group" "break_glass" {
  display_name            = local.break_glass.cloud_group
  description             = "The cloud break-glass accounts. Every Conditional Access policy excludes this group. AMP Section 11."
  security_enabled        = true
  prevent_duplicate_names = true
  members                 = [for u in azuread_user.break_glass : u.object_id]
}

resource "azuread_directory_role_assignment" "break_glass" {
  for_each            = local.cloud_accounts
  role_id             = local.global_admin_id
  principal_object_id = azuread_user.break_glass[each.key].object_id
}

# The FIDO2 method is enabled only for the FIDO2 break-glass account, with attestation
# enforced, so no other user can register a key. Everyone else keeps signing in with a
# certificate.
resource "azuread_group" "break_glass_fido2" {
  display_name            = "${local.break_glass.cloud_group} FIDO2"
  description             = "The break-glass account that signs in with a FIDO2 key. AMP Section 11."
  security_enabled        = true
  prevent_duplicate_names = true
  members                 = [for id in local.fido2_accounts : azuread_user.break_glass[id].object_id]
}

resource "msgraph_update_resource" "fido2_method" {
  url = "policies/authenticationMethodsPolicy/authenticationMethodConfigurations/Fido2"
  body = {
    "@odata.type"                    = "#microsoft.graph.fido2AuthenticationMethodConfiguration"
    state                            = "enabled"
    isAttestationEnforced            = true
    isSelfServiceRegistrationAllowed = false
    includeTargets = [{
      targetType = "group"
      id         = azuread_group.break_glass_fido2.object_id
    }]
  }
}
