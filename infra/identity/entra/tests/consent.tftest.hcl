# Tests for application consent and the synchronization features, ID-1.6.1 and ID-1.5.3,
# against a mock provider so they need no tenant. Run from infra/identity/entra: tofu test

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
    identrust-eca-s23     = "TU9DSw=="
    widepoint-orc-eca-8   = "TU9DSw=="
    kestrel-breakglass-ca = "TU9DSw=="
  }
}

# The cloud-only break-glass group gets its own ID, so an exclusion of it cannot be
# satisfied by some other group's mocked ID.
override_resource {
  target = azuread_group.break_glass
  values = { object_id = "99999999-9999-9999-9999-999999999999" }
}

run "no_user_may_consent" {
  command = plan

  assert {
    condition     = length(msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.permissionGrantPoliciesAssigned) == 0
    error_message = "No permission grant policy is assigned to users, so no user, group owner, or team owner may consent."
  }
  assert {
    condition     = msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToCreateApps == false
    error_message = "Only administrators register applications."
  }
}

run "administrators_review_every_request" {
  command = plan

  assert {
    condition     = msgraph_update_resource.admin_consent_workflow.update_method == "PUT" && msgraph_update_resource.admin_consent_workflow.body.isEnabled
    error_message = "The admin consent workflow is on, and written whole."
  }
  assert {
    condition     = startswith(msgraph_update_resource.admin_consent_workflow.body.reviewers[0].query, "/groups/") && msgraph_update_resource.admin_consent_workflow.body.requestDurationInDays <= 30
    error_message = "A group reviews each request, and a request no one decides expires."
  }
}

run "applications_hold_no_password_and_short_credentials" {
  command = plan

  assert {
    condition     = msgraph_update_resource.app_credentials.body.isEnabled && [for r in msgraph_update_resource.app_credentials.body.applicationRestrictions.passwordCredentials : r.state if r.restrictionType == "passwordAddition"][0] == "enabled"
    error_message = "No application may add a password."
  }
  assert {
    condition     = [for r in msgraph_update_resource.app_credentials.body.applicationRestrictions.passwordCredentials : r.maxLifetime if r.restrictionType == "passwordLifetime"][0] == "P181D" && msgraph_update_resource.app_credentials.body.applicationRestrictions.keyCredentials[0].maxLifetime == "P366D"
    error_message = "Passwords last at most 180 days and certificates 365, one day above each because Entra ID compares with less than."
  }
}

run "sync_features_wait_for_a_global_administrator" {
  command = plan

  assert {
    condition     = length(msgraph_update_resource.sync_features) == 0
    error_message = "An ordinary run does not touch the settings only a Global Administrator may change."
  }
}

run "sync_features_block_takeover" {
  command = plan

  variables {
    global_admin_apply = true
  }

  assert {
    condition     = msgraph_update_resource.sync_features[0].body.features.blockSoftMatchEnabled && msgraph_update_resource.sync_features[0].body.features.blockCloudObjectTakeoverThroughHardMatchEnabled
    error_message = "No synchronized object may take over a cloud account by soft or hard match."
  }
}
