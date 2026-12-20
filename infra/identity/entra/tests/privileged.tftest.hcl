# Tests for just-in-time group activation, against a mock provider so they need no tenant.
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

# The cloud-only break-glass group gets its own ID, so an exclusion of it cannot be
# satisfied by some other group's mocked ID.
override_resource {
  target = azuread_group.break_glass
  values = { object_id = "99999999-9999-9999-9999-999999999999" }
}

run "no_group_membership_is_standing" {
  command = plan

  assert {
    condition     = alltrue([for p in azuread_group_role_management_policy.admins : p.eligible_assignment_rules[0].expiration_required && p.active_assignment_rules[0].expiration_required])
    error_message = "Every eligible and active membership expires."
  }
  assert {
    condition     = alltrue([for p in azuread_group_role_management_policy.admins : p.activation_rules[0].require_justification && p.activation_rules[0].require_multifactor_authentication])
    error_message = "Every activation needs a justification and a fresh certificate sign-in."
  }
}

run "tier0_is_one_hour_with_approval" {
  command = plan

  assert {
    condition     = azuread_group_role_management_policy.admins["KESTREL Tier 0 Identity Administrators"].activation_rules[0].maximum_duration == "PT1H" && azuread_group_role_management_policy.admins["KESTREL Tier 0 Identity Administrators"].activation_rules[0].require_approval
    error_message = "Tier 0 activates for at most one hour, with another Tier 0 administrator's approval."
  }
  assert {
    condition     = azuread_group_role_management_policy.admins["KESTREL IT Operations Account Administrators"].activation_rules[0].maximum_duration == "PT4H"
    error_message = "Tier 1 activates for at most four hours."
  }
}

run "each_tier_administers_only_from_its_own_devices" {
  command = plan

  assert {
    condition     = strcontains(azuread_conditional_access_policy.admin_origin["tier0"].conditions[0].devices[0].filter[0].rule, "KPAW-") && azuread_conditional_access_policy.admin_origin["tier0"].conditions[0].devices[0].filter[0].mode == "exclude"
    error_message = "Tier 0 accounts are blocked everywhere but the privileged access workstations."
  }
  assert {
    condition     = strcontains(azuread_conditional_access_policy.admin_origin["tier1"].conditions[0].devices[0].filter[0].rule, "avd-plat-")
    error_message = "Tier 1 accounts are blocked everywhere but the platform VDI pool."
  }
  assert {
    condition     = alltrue([for p in azuread_conditional_access_policy.admin_origin : tolist(p.grant_controls[0].built_in_controls) == tolist(["block"]) && contains(p.conditions[0].users[0].excluded_groups, azuread_group.break_glass.object_id)])
    error_message = "Each policy blocks, and spares the break-glass accounts."
  }
}

run "directory_roles_follow_the_baseline" {
  command = plan

  assert {
    condition     = length([for k, v in azuread_directory_role_assignment.tenant : k if startswith(k, "KESTREL Tier 0 Identity Administrators|")]) == 6
    error_message = "The Tier 0 group holds its six tenant-wide directory roles."
  }
  assert {
    condition     = alltrue([for k, v in azuread_directory_role_assignment.tenant : !strcontains(k, "|Global Administrator")])
    error_message = "No group holds Global Administrator, which only the break-glass accounts hold."
  }
  assert {
    condition     = alltrue([for k, v in azuread_directory_role_assignment.tenant : !startswith(k, "KESTREL IT Operations Account Administrators|")])
    error_message = "IT Operations holds its roles only within the administrative units, never tenant-wide."
  }
  assert {
    condition     = alltrue([for k, v in azuread_directory_role_assignment.tenant : !startswith(k, "KESTREL EDR Responders|")])
    error_message = "The endpoint responders hold no directory role, which would reach every Defender device group. Their Defender custom role is scoped to theirs (DI-5.5)."
  }
}
