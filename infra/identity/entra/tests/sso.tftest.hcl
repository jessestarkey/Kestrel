# Tests for single sign-on and the vendor desktop policy, against mock providers so they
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
    widepoint-orc-eca-8   = "TU9DSw=="
    widepoint-orc-eca-9   = "TU9DSw=="
    kestrel-breakglass-ca = "TU9DSw=="
  }
}

run "applications_trust_only_this_tenant_with_no_implicit_grant" {
  command = plan

  assert {
    condition     = length(azuread_application.sso) == 6
    error_message = "Each of the six Entra entries in sso.yaml has an application."
  }
  assert {
    condition     = alltrue([for a in azuread_application.sso : a.sign_in_audience == "AzureADMyOrg" && !a.fallback_public_client_enabled])
    error_message = "Every application trusts only KESTREL's tenant and is never a public client."
  }
  assert {
    condition     = alltrue([for a in azuread_application.sso : !a.web[0].implicit_grant[0].access_token_issuance_enabled && !a.web[0].implicit_grant[0].id_token_issuance_enabled])
    error_message = "No application may use the implicit grant."
  }
  assert {
    condition     = alltrue([for a in azuread_application.sso : alltrue([for u in setunion(a.web[0].redirect_uris, a.single_page_application[0].redirect_uris) : startswith(u, "https://") && !strcontains(u, "*")])])
    error_message = "Every redirect URI is exact and https."
  }
  assert {
    condition     = length(azuread_application.sso["dependency-track"].single_page_application[0].redirect_uris) == 1 && length(azuread_application.sso["dependency-track"].web[0].redirect_uris) == 0
    error_message = "A browser application registers only single-page redirects, so Entra ID requires PKCE."
  }
}

run "only_assigned_bundles_get_tokens" {
  command = plan

  assert {
    condition     = alltrue([for s in azuread_service_principal.sso : s.app_role_assignment_required])
    error_message = "Every application must require an assignment before Entra ID issues a token."
  }
  assert {
    condition     = length([for k, v in azuread_app_role_assignment.sso : k if startswith(k, "gitlab|developer|")]) == 7
    error_message = "GitLab is assigned to each team's developer group."
  }
}

run "admin_portals_ask_again_each_hour" {
  command = plan

  assert {
    condition     = azuread_conditional_access_policy.admin_portals.conditions[0].applications[0].included_applications == tolist(["MicrosoftAdminPortals"])
    error_message = "The policy covers Microsoft's admin portals."
  }
  assert {
    condition     = azuread_conditional_access_policy.admin_portals.session_controls[0].sign_in_frequency == 1 && azuread_conditional_access_policy.admin_portals.session_controls[0].sign_in_frequency_period == "hours"
    error_message = "Administrators sign in again every hour."
  }
  assert {
    condition     = length(azuread_conditional_access_policy.admin_consoles) == 0
    error_message = "No cloud application is an administrative console today."
  }
}

run "a_bundle_without_groups_is_refused" {
  command = plan

  variables {
    sso_bundle_groups = { developer = ["00000000-0000-0000-0000-00000000a310"] }
  }

  expect_failures = [var.sso_bundle_groups]
}

run "vendors_reach_only_the_vendor_desktop" {
  command = plan

  assert {
    condition     = azuread_conditional_access_policy.vendor_desktop_only.grant_controls[0].built_in_controls == tolist(["block"])
    error_message = "Vendor accounts are blocked everywhere else."
  }
  assert {
    condition     = azuread_conditional_access_policy.vendor_desktop_only.conditions[0].users[0].included_groups == tolist([var.sign_in_groups["vendor_users"]])
    error_message = "The policy names the vendor sign-in group."
  }
  assert {
    condition     = contains(azuread_conditional_access_policy.vendor_desktop_only.conditions[0].applications[0].excluded_applications, "9cdead84-a844-4324-93f2-b2e6bb768d07") && contains(azuread_conditional_access_policy.vendor_desktop_only.conditions[0].applications[0].excluded_applications, "270efc09-cd0d-444b-a71f-39af4910ec45")
    error_message = "Only the desktop's own apps are left open."
  }
}
