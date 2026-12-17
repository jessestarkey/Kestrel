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
  tier0    = yamldecode(file("${path.module}/../tier0.yaml"))
  # What a member holds before any role, ID-2.4.1 under ../non-privileged.yaml.
  default_permissions = yamldecode(file("${path.module}/../non-privileged.yaml")).default_permissions.entra
  # Restricted Guest User, the most limited guest role Entra ID has.
  restricted_guest_role = "2af84b1e-32c8-42b7-82bc-daa82404023b"
}

# Only administrators register applications, and guests see only their own directory
# objects and are invited only by administrators and Guest Inviters. MS.AAD.5.1, 8.1, 8.2.
# A member may otherwise create no group, tenant, or subscription, read no BitLocker key,
# and use no self-service password reset, under ID-2.4.1's default permissions. No user,
# group owner, or team owner may consent to an application, since an empty list assigns
# no permission grant policy. MS.AAD.5.2 and ID-1.6.1.
resource "msgraph_update_resource" "authorization_policy" {
  url = "policies/authorizationPolicy"
  body = merge(local.default_permissions.tenant, {
    allowInvitesFrom = "adminsAndGuestInviters"
    guestUserRoleId  = local.restricted_guest_role
    defaultUserRolePermissions = merge(local.default_permissions.default_user_role, {
      permissionGrantPoliciesAssigned = local.baseline.consent.user_consent_policies
    })
  })
}

# A user who needs an application asks through the admin consent workflow, and the Tier 0
# identity administrators review it against the application's intake. Graph replaces this
# policy whole, so it is written with PUT. MS.AAD.5.3 and ID-1.6.1.
resource "msgraph_update_resource" "admin_consent_workflow" {
  url           = "policies/adminConsentRequestPolicy"
  update_method = "PUT"
  body = {
    isEnabled             = true
    notifyReviewers       = true
    remindersEnabled      = true
    requestDurationInDays = local.baseline.consent.request_days
    reviewers = [{
      query     = "/groups/${azuread_group.admins[local.baseline.consent.reviewers].object_id}/transitiveMembers/microsoft.graph.user"
      queryType = "MicrosoftGraph"
    }]
  }
}

# No application may add a password, and any credential it holds is short-lived. Entra
# ID compares each lifetime with less than, so each limit is set one day above the
# baseline's. MS.AAD.5.5, 5.6, and 5.7, and ID-1.6.1.
resource "msgraph_update_resource" "app_credentials" {
  url = "policies/defaultAppManagementPolicy"
  body = {
    isEnabled = true
    applicationRestrictions = {
      passwordCredentials = [
        { restrictionType = "passwordAddition", state = "enabled", maxLifetime = null, restrictForAppsCreatedAfterDateTime = local.baseline.consent.app_credentials.applies_from },
        { restrictionType = "passwordLifetime", state = "enabled", maxLifetime = "P${local.baseline.consent.app_credentials.password_max_days + 1}D", restrictForAppsCreatedAfterDateTime = local.baseline.consent.app_credentials.applies_from },
      ]
      keyCredentials = [
        { restrictionType = "asymmetricKeyLifetime", state = "enabled", maxLifetime = "P${local.baseline.consent.app_credentials.certificate_max_days + 1}D", restrictForAppsCreatedAfterDateTime = local.baseline.consent.app_credentials.applies_from },
      ]
    }
  }
}

# The directory's only cloud users are the break-glass accounts, so no object Entra
# Connect brings in may take one over by matching its address or its source anchor.
# ID-1.5.3. Graph lets only a Global Administrator set these, and only the break-glass
# accounts hold that role, so the resource is built only when the custodians apply the
# root with global_admin_apply under a change record. Every other run leaves it alone.
resource "msgraph_update_resource" "sync_features" {
  count = var.global_admin_apply ? 1 : 0
  url   = "directory/onPremisesSynchronization/${var.tenant_id}"
  body = {
    features = {
      blockSoftMatchEnabled                           = local.tier0.synchronization.block_soft_match
      blockCloudObjectTakeoverThroughHardMatchEnabled = local.tier0.synchronization.block_hard_match_takeover
    }
  }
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
