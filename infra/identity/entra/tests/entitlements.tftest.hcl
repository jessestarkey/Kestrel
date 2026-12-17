# Tests for the VDI access packages, against a mock provider so they need no tenant.
# Run from infra/identity/entra: tofu test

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

run "every_pool_is_granted_only_by_approval" {
  command = plan

  assert {
    condition     = length(azuread_access_package_assignment_policy.vdi) == 5
    error_message = "Each of the five VDI host pools has one access package policy."
  }
  assert {
    condition     = alltrue([for p in azuread_access_package_assignment_policy.vdi : p.approval_settings[0].approval_required && p.approval_settings[0].requestor_justification_required])
    error_message = "Every request needs a justification and an approval."
  }
  assert {
    condition     = alltrue([for p in azuread_access_package_assignment_policy.vdi : p.requestor_settings[0].scope_type == "SpecificDirectorySubjects"])
    error_message = "Only the named bundle groups may request a pool."
  }
}

run "assignments_expire_and_are_reviewed" {
  command = plan

  assert {
    condition     = alltrue([for p in azuread_access_package_assignment_policy.vdi : p.duration_in_days == 180])
    error_message = "Every assignment lasts 180 days."
  }
  assert {
    condition     = alltrue([for p in azuread_access_package_assignment_policy.vdi : p.assignment_review_settings[0].review_frequency == "quarterly" && p.assignment_review_settings[0].access_review_timeout_behavior == "removeAccess"])
    error_message = "Members are reviewed quarterly and lose access without a decision."
  }
}

run "an_approver_cannot_request_its_own_pool" {
  command = plan

  variables {
    vdi_access = {
      platform = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a041"], approver_group_id = "00000000-0000-0000-0000-00000000a041" }
    }
  }

  expect_failures = [var.vdi_access]
}
