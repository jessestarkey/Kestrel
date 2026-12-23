# Tests for KESTREL's sign-in policy, against a mock provider so they need no tenant.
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
    widepoint-orc-eca-8   = "TU9DSw=="
    widepoint-orc-eca-9   = "TU9DSw=="
    kestrel-breakglass-ca = "TU9DSw=="
  }
}

# The cloud-only break-glass group gets its own ID, so an exclusion of it cannot be
# satisfied by some other group's mocked ID.
override_resource {
  target = azuread_group.break_glass
  values = { object_id = "99999999-9999-9999-9999-999999999999" }
}

run "every_strength_is_a_hardware_certificate" {
  command = plan

  assert {
    condition     = alltrue([for s in azuread_authentication_strength_policy.this : tolist(s.allowed_combinations) == tolist(["x509CertificateMultiFactor"])])
    error_message = "Each strength allows only multifactor certificate sign-in."
  }
  assert {
    condition     = !contains(azuread_authentication_strength_policy_x509_combination_configuration.this["dod-hardware"].allowed_policy_oids, "2.16.840.1.101.2.1.11.10") && length(azuread_authentication_strength_policy_x509_combination_configuration.this["dod-hardware"].allowed_policy_oids) == 3
    error_message = "The DoD strength accepts only the three current Medium Hardware OIDs, never the deprecated PIV-Auth OID."
  }
}

run "every_policy_requires_the_banner_and_spares_break_glass" {
  command = plan

  assert {
    condition     = alltrue([for p in concat([azuread_conditional_access_policy.default], values(azuread_conditional_access_policy.population)) : tolist(p.grant_controls[0].terms_of_use) == tolist([var.notice_agreement_id]) && p.grant_controls[0].operator == "AND"])
    error_message = "Every sign-in policy requires the strength and the banner's acceptance together."
  }
  assert {
    condition     = alltrue([for p in concat([azuread_conditional_access_policy.default, azuread_conditional_access_policy.block_legacy], values(azuread_conditional_access_policy.population)) : contains(p.conditions[0].users[0].excluded_groups, azuread_group.break_glass.object_id)])
    error_message = "Every policy excludes the break-glass accounts."
  }
  assert {
    condition     = contains(azuread_conditional_access_policy.default.conditions[0].users[0].excluded_groups, var.sign_in_groups["vendor_users"]) && contains(azuread_conditional_access_policy.default.conditions[0].users[0].excluded_groups, var.sign_in_groups["partner_users"])
    error_message = "Vendors and partners fall under their own policies, not the DoD one."
  }
}

run "legacy_authentication_is_blocked" {
  command = plan

  assert {
    condition     = tolist(azuread_conditional_access_policy.block_legacy.grant_controls[0].built_in_controls) == tolist(["block"])
    error_message = "Legacy clients, which cannot present a certificate, are blocked."
  }
}

run "a_policy_cannot_be_turned_off" {
  command = plan
  variables {
    policy_state = "disabled"
  }
  expect_failures = [var.policy_state]
}

run "risky_users_and_sign_ins_are_stopped" {
  command = plan

  assert {
    condition     = tolist(azuread_conditional_access_policy.block_user_risk.conditions[0].user_risk_levels) == tolist(["high"]) && contains(azuread_conditional_access_policy.block_user_risk.grant_controls[0].built_in_controls, "block")
    error_message = "A high-risk user is blocked."
  }
  assert {
    condition     = tolist(azuread_conditional_access_policy.block_sign_in_risk.conditions[0].sign_in_risk_levels) == tolist(["high"]) && contains(azuread_conditional_access_policy.block_sign_in_risk.grant_controls[0].built_in_controls, "block")
    error_message = "A high-risk sign-in is blocked, as AMP Section 7 requires."
  }
  assert {
    condition     = contains(azuread_conditional_access_policy.reauthenticate_sign_in_risk.conditions[0].sign_in_risk_levels, "medium") && azuread_conditional_access_policy.reauthenticate_sign_in_risk.session_controls[0].sign_in_frequency_interval == "everyTime"
    error_message = "A medium-risk sign-in signs in again every time."
  }
  assert {
    condition     = length(azuread_conditional_access_policy.block_device_code) == 1 && contains(azuread_conditional_access_policy.block_device_code[0].conditions[0].authentication_flow_transfer_methods, "deviceCodeFlow")
    error_message = "Device code sign-in is blocked."
  }
}

run "phone_and_mailbox_methods_are_disabled" {
  command = plan

  assert {
    condition     = toset(keys(msgraph_update_resource.disabled_method)) == toset(["Sms", "Voice", "Email", "MicrosoftAuthenticator"])
    error_message = "SMS, voice, email, and Authenticator are disabled."
  }
  assert {
    condition     = msgraph_update_resource.authorization_policy.body.defaultUserRolePermissions.allowedToCreateApps == false
    error_message = "Only administrators register applications."
  }
}
