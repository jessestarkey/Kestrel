# Tenant-wide settings the azuread provider does not manage, set through Microsoft Graph.
# ID-1.4.2, under ../tenant-baseline.yaml, which maps each to its SCuBA policy.
#
# Each resource PATCHes a singleton the tenant already has. Removing one leaves the
# setting as it is, so a change is made by editing the value here, never by deleting it.

provider "msgraph" {
  # Must name the same cloud as the azuread provider in main.tf.
  environment = "usgovernmentl5"
  tenant_id   = var.tenant_id
}

locals {
  baseline = yamldecode(file("${path.module}/../tenant-baseline.yaml"))
  # What a member holds before any role, ID-2.4.1 under ../non-privileged.yaml.
  default_permissions = yamldecode(file("${path.module}/../non-privileged.yaml")).default_permissions.entra
  # Restricted Guest User, the most limited guest role Entra ID has.
  restricted_guest_role = "2af84b1e-32c8-42b7-82bc-daa82404023b"
}

# Only administrators register applications, and guests see only their own directory
# objects and are invited only by administrators and Guest Inviters. MS.AAD.5.1, 8.1, 8.2.
# A member may otherwise create no group, tenant, or subscription, read no BitLocker key,
# and use no self-service password reset, under ID-2.4.1's default permissions.
resource "msgraph_update_resource" "authorization_policy" {
  url = "policies/authorizationPolicy"
  body = merge(local.default_permissions.tenant, {
    allowInvitesFrom           = "adminsAndGuestInviters"
    guestUserRoleId            = local.restricted_guest_role
    defaultUserRolePermissions = local.default_permissions.default_user_role
  })
}

# Every user signs in with a certificate, so no method that a phone or mailbox can satisfy
# stays enabled, and the legacy MFA and SSPR policies are retired. MS.AAD.3.3, 3.4, 3.5.
resource "msgraph_update_resource" "authentication_methods_policy" {
  url = "policies/authenticationMethodsPolicy"
  body = {
    policyMigrationState = "migrationComplete"
  }
}

resource "msgraph_update_resource" "disabled_method" {
  for_each = toset(local.baseline.disabled_methods)
  url      = "policies/authenticationMethodsPolicy/authenticationMethodConfigurations/${each.key}"
  body = {
    "@odata.type" = "#microsoft.graph.${lower(substr(each.key, 0, 1))}${substr(each.key, 1, -1)}AuthenticationMethodConfiguration"
    state         = "disabled"
  }
}
