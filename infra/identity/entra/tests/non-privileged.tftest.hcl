# Tests for the tenant's default member permissions, ID-2.4.1, against mock providers so
# they need no tenant. Run from infra/identity/entra: tofu test

mock_provider "azuread" {
  mock_resource "azuread_app_role_assignment" {
    defaults = { id = "/servicePrincipals/99999999-9999-9999-9999-999999999999/appRoleAssignedTo/x" }
  }
  mock_data "azuread_service_principal" {
    defaults = {
      object_id    = "99999999-9999-9999-9999-999999999999"
      app_role_ids = { "User.Read.All" = "df021288-bdef-4463-88db-98f22de89214", "GroupMember.Read.All" = "98830695-27a2-44f7-8c18-0c3ebc9698f6" }
    }
  }
  mock_resource "azuread_user" {
    defaults = { object_id = "88888888-8888-8888-8888-888888888888" }
  }
  mock_resource "azuread_application_registration" {
    defaults = { client_id = "44444444-4444-4444-4444-444444444444", id = "/applications/55555555-5555-5555-5555-555555555555" }
  }
  mock_resource "azuread_group" {
    defaults = { object_id = "11111111-1111-1111-1111-111111111111" }
  }
  mock_resource "azuread_directory_role" {
    defaults = { object_id = "22222222-2222-2222-2222-222222222222" }
  }
  mock_resource "azuread_administrative_unit" {
    defaults = { object_id = "33333333-3333-3333-3333-333333333333" }
  }
  mock_resource "azuread_access_package_catalog" {
    defaults = { id = "66666666-6666-6666-6666-666666666666" }
  }
  mock_resource "azuread_access_package" {
    defaults = { id = "77777777-7777-7777-7777-777777777777" }
  }
  mock_resource "azuread_access_package_resource_catalog_association" {
    defaults = { id = "66666666-6666-6666-6666-666666666666/AadGroup/11111111-1111-1111-1111-111111111111" }
  }
  mock_resource "azuread_authentication_strength_policy" {
    defaults = { id = "/policies/authenticationStrengthPolicies/00000000-0000-0000-0000-00000000b001" }
  }
  mock_resource "azuread_application" {
    defaults = { client_id = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa", object_id = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb", id = "/applications/bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb" }
  }
  mock_resource "azuread_named_location" {
    defaults = { id = "dddddddd-dddd-dddd-dddd-dddddddddddd" }
  }
  mock_resource "azuread_service_principal" {
    defaults = { object_id = "cccccccc-cccc-cccc-cccc-cccccccccccc", id = "/servicePrincipals/cccccccc-cccc-cccc-cccc-cccccccccccc" }
  }
}

mock_provider "msgraph" {}

variables {
  tenant_id        = "00000000-0000-0000-0000-000000000000"
  state_passphrase = "test-only-passphrase"
  trust_anchor_certificates = {
    dod-root-ca-3         = "TU9DSw=="
    dod-root-ca-6         = "TU9DSw=="
    dod-id-ca-72          = "TU9DSw=="
    dod-id-ca-73          = "TU9DSw=="
    eca-root-ca-4         = "TU9DSw=="
    widepoint-orc-eca-8   = "TU9DSw=="
    widepoint-orc-eca-9   = "TU9DSw=="
    kestrel-breakglass-ca = "TU9DSw=="
  }
}

run "a_member_holds_only_the_default_permissions_the_amp_sets" {
  command = plan

  assert {
    condition = alltrue([
      msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToCreateApps == false,
      msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToCreateSecurityGroups == false,
      msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToCreateTenants == false,
      msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToReadBitlockerKeysForOwnedDevice == false,
    ])
    error_message = "A member may register no application and create no group or tenant, and reads no BitLocker key."
  }
  assert {
    condition     = msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToReadOtherUsers == true
    error_message = "Members keep reading the directory, which Microsoft warns must never be turned off."
  }
  assert {
    condition = alltrue([
      msgraph_update_resource.authorization_policy.body.allowedToSignUpEmailBasedSubscriptions == false,
      msgraph_update_resource.authorization_policy.body.allowEmailVerifiedUsersToJoinOrganization == false,
      msgraph_update_resource.authorization_policy.body.allowedToUseSSPR == false,
      msgraph_update_resource.authorization_policy.body.blockMsolPowerShell == true,
    ])
    error_message = "No self-service sign-up, email-verified join, or password reset, and MSOL PowerShell is blocked."
  }
  assert {
    condition     = msgraph_update_resource.authorization_policy.body.allowInvitesFrom == "adminsAndGuestInviters" && msgraph_update_resource.authorization_policy.body.guestUserRoleId == "2af84b1e-32c8-42b7-82bc-daa82404023b"
    error_message = "Merging the default permissions keeps the guest settings."
  }
}

# ID-2.4.3. Each custom role is an app role on its application's registration, which has
# no other role, requires an assignment, and is assigned only to its own team's bundle.
run "custom_roles_are_app_roles_held_only_by_their_team" {
  command = plan

  assert {
    condition     = toset(keys(azuread_application.custom)) == toset(["analyst-portal", "workbench"])
    error_message = "The analyst portal and the workbench each get a registration for their custom roles."
  }
  assert {
    condition     = alltrue([for a in azuread_application.custom : length(a.app_role) == 1 && alltrue([for r in a.app_role : r.allowed_member_types == toset(["User"])])])
    error_message = "Each registration carries only its custom role, for users."
  }
  assert {
    condition     = alltrue([for s in azuread_service_principal.custom : s.app_role_assignment_required])
    error_message = "No one receives a token for the application without an assignment."
  }
  assert {
    condition     = alltrue([for k, a in azuread_app_role_assignment.custom : contains(var.sso_bundle_groups[split("|", k)[1]], a.principal_object_id) && contains(["imagery-analyst", "signals-analyst"], split("|", k)[1])])
    error_message = "Only the analyst bundles' groups are assigned a custom role."
  }
  assert {
    condition     = alltrue([for k, a in azuread_app_role_assignment.custom : (split("|", k)[0] == "mt1-analyst") == (split("|", k)[1] == "imagery-analyst")])
    error_message = "Each team's role goes only to its own team's bundle."
  }
}
