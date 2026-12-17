# Tests for KESTREL's Entra ID segmentation, run against a mock provider so they need
# no tenant: tofu test, from infra/identity/entra.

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

run "every_unit_gets_scoped_account_roles" {
  command = plan

  assert {
    condition     = length(azuread_administrative_unit_role_member.scoped) == length(var.units) * 3
    error_message = "Each unit should get User, Groups, and Authentication Administrator, scoped to it."
  }
}

run "tier0_is_administered_only_by_tier0" {
  command = plan

  assert {
    condition = alltrue([
      for k, g in local.grants : g.group == "KESTREL Tier 0 Identity Administrators" if g.unit == "Tier 0"
    ])
    error_message = "Only the Tier 0 identity administrators may administer the Tier 0 unit."
  }

  assert {
    condition = alltrue([
      for k, g in local.grants : g.group != "KESTREL Tier 0 Identity Administrators" if g.unit != "Tier 0"
    ])
    error_message = "The Tier 0 administrators should not be used for everyday team accounts."
  }

  assert {
    condition     = azuread_administrative_unit.team["Tier 0"].hidden_membership_enabled == true
    error_message = "Tier 0 membership should be hidden from everyone but its administrators."
  }
}

run "it_operations_cannot_be_given_tier0" {
  command = plan

  variables {
    units = {
      "Tier 0" = { description = "Tier 0", administered_by = "KESTREL IT Operations Account Administrators" }
    }
  }

  expect_failures = [var.units]
}
