# Tests for KESTREL's session and token lifetimes, ID-2.6.5, against a mock provider so they
# need no tenant. Run from infra/identity/entra: tofu test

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

run "every_population_signs_in_again_after_eight_hours" {
  command = plan

  assert {
    condition     = azuread_conditional_access_policy.default.session_controls[0].sign_in_frequency == 8 && azuread_conditional_access_policy.default.session_controls[0].sign_in_frequency_period == "hours"
    error_message = "The all-users policy asks for a fresh sign-in after eight hours."
  }
  assert {
    condition     = alltrue([for p in azuread_conditional_access_policy.population : p.session_controls[0].sign_in_frequency == 8 && p.session_controls[0].persistent_browser_mode == "never"])
    error_message = "Each population's policy asks again after eight hours and never keeps the browser session."
  }
  assert {
    condition     = azuread_conditional_access_policy.default.session_controls[0].persistent_browser_mode == "never"
    error_message = "The browser never keeps a session after it closes."
  }
}

run "tokens_last_an_hour_and_web_apps_idle_out" {
  command = plan

  assert {
    condition     = jsondecode(msgraph_resource.token_lifetime.body.definition[0]).TokenLifetimePolicy.AccessTokenLifetime == "01:00:00" && msgraph_resource.token_lifetime.body.isOrganizationDefault
    error_message = "The organization default policy fixes access tokens at one hour."
  }
  assert {
    condition     = jsondecode(msgraph_resource.web_idle_timeout.body.definition[0]).ActivityBasedTimeoutPolicy.ApplicationPolicies[0].WebSessionIdleTimeout == "00:15:00"
    error_message = "Microsoft 365's web apps sign a user out after 15 idle minutes."
  }
}

run "a_medium_risk_user_signs_in_again_every_time" {
  command = plan

  assert {
    condition     = azuread_conditional_access_policy.reauthenticate_user_risk.conditions[0].user_risk_levels == tolist(["medium"])
    error_message = "A user rated medium risk is stepped up. ID-2.6.2."
  }
  assert {
    condition     = azuread_conditional_access_policy.reauthenticate_user_risk.session_controls[0].sign_in_frequency_interval == "everyTime"
    error_message = "The step-up asks for a fresh certificate sign-in at every token request."
  }
  assert {
    condition     = contains(azuread_conditional_access_policy.reauthenticate_user_risk.conditions[0].users[0].excluded_groups, "99999999-9999-9999-9999-999999999999")
    error_message = "Break-glass accounts stay excluded."
  }
}

run "token_protection_binds_sessions_on_kestrel_devices" {
  command = plan

  assert {
    condition     = msgraph_resource.token_protection.body.sessionControls.secureSignInSession.isEnabled && msgraph_resource.token_protection.api_version == "beta"
    error_message = "Token protection is on, through Graph beta. ID-2.6.6."
  }
  assert {
    condition     = msgraph_resource.token_protection.body.conditions.devices.deviceFilter.mode == "include" && strcontains(msgraph_resource.token_protection.body.conditions.devices.deviceFilter.rule, "KPAW-") && strcontains(msgraph_resource.token_protection.body.conditions.devices.deviceFilter.rule, "avd-")
    error_message = "Only the privileged access workstations and VDI session hosts are in scope, since other devices are not registered in the tenant."
  }
  assert {
    condition     = msgraph_resource.token_protection.body.conditions.platforms.includePlatforms == ["windows"] && msgraph_resource.token_protection.body.conditions.clientAppTypes == ["mobileAppsAndDesktopClients"]
    error_message = "Token protection applies to Windows desktop clients."
  }
}
