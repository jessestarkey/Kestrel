# Tests for the adaptive access policies, against mock providers so they need no tenant.
# ID-2.5.1. Run from infra/identity/entra: tofu test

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

run "each_party_is_held_to_its_managed_egress" {
  command = plan

  assert {
    condition     = length(azuread_conditional_access_policy.party_egress) == 2 && alltrue([for p in azuread_conditional_access_policy.party_egress : one(p.grant_controls[0].built_in_controls) == "block"])
    error_message = "The performer and the parent organization each get a policy that blocks sign-in from anywhere else."
  }

  assert {
    condition     = alltrue([for k, p in azuread_conditional_access_policy.party_egress : one(p.conditions[0].locations[0].included_locations) == "All" && length(p.conditions[0].locations[0].excluded_locations) == 1])
    error_message = "Each policy covers every location except the party's own managed egress."
  }

  assert {
    condition     = alltrue([for l in azuread_named_location.party_egress : !l.ip[0].trusted])
    error_message = "A party's egress is never marked trusted, so it lowers no other policy's bar."
  }
}

run "the_performer_policy_covers_the_proxy_and_the_desktops" {
  command = plan

  assert {
    condition     = contains(azuread_conditional_access_policy.party_egress["performer"].conditions[0].applications[0].included_applications, "9cdead84-a844-4324-93f2-b2e6bb768d07")
    error_message = "Performer sessions to Azure Virtual Desktop are held to the performer's egress."
  }

  assert {
    condition     = !contains(azuread_conditional_access_policy.party_egress["parent-org"].conditions[0].applications[0].included_applications, "9cdead84-a844-4324-93f2-b2e6bb768d07")
    error_message = "Program office staff use the proxy alone, so their policy names no desktop."
  }

  assert {
    condition     = alltrue([for p in azuread_conditional_access_policy.party_egress : contains(p.conditions[0].users[0].excluded_groups, azuread_group.break_glass.object_id)])
    error_message = "Break-glass accounts stay excluded, as with every policy."
  }
}
