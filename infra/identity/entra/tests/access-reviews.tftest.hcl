# Tests for the recurring access reviews, ID-1.9.3 and ID-1.9.6, against a mock provider so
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

# The cloud-only break-glass group gets its own ID, so an exclusion of it cannot be
# satisfied by some other group's mocked ID.
override_resource {
  target = azuread_group.break_glass
  values = { object_id = "99999999-9999-9999-9999-999999999999" }
}

run "every_entra_campaign_reviews_each_scope_group" {
  command = plan

  # Privileged 9 (five cloud groups, two tier groups, two bundles), operators 2, external
  # parties 3, and team members 13, since developers hold one group per team.
  assert {
    condition     = length(msgraph_resource.access_review) == 27
    error_message = "Each scope group of each Entra campaign has one recurring review, and partners wait for Phase 3."
  }
  assert {
    condition     = alltrue([for r in msgraph_resource.access_review : startswith(r.body.scope.query, "/groups/") && endswith(r.body.scope.query, "/transitiveMembers")])
    error_message = "Each review covers one group's members, nested membership included."
  }
}

run "an_undecided_member_loses_access_after_fourteen_days" {
  command = plan

  assert {
    condition     = alltrue([for r in msgraph_resource.access_review : r.body.settings.defaultDecisionEnabled && r.body.settings.defaultDecision == "Deny" && r.body.settings.instanceDurationInDays == 14])
    error_message = "Every review lasts 14 days and denies whatever its reviewer leaves undecided."
  }
  assert {
    condition     = alltrue([for r in msgraph_resource.access_review : r.body.settings.justificationRequiredOnApproval && r.body.settings.reminderNotificationsEnabled])
    error_message = "Every approval needs a justification, and Entra ID sends its halfway reminder."
  }
}

run "only_cloud_groups_apply_their_own_decisions" {
  command = plan

  assert {
    condition     = length([for k, r in msgraph_resource.access_review : k if r.body.settings.autoApplyDecisionsEnabled]) == 5
    error_message = "Only the five cloud privileged groups apply decisions, since Entra ID cannot change a synchronized group."
  }
  assert {
    condition     = alltrue([for k, r in msgraph_resource.access_review : r.body.settings.autoApplyDecisionsEnabled == false if startswith(k, "team-members|")])
    error_message = "Team member groups come from Active Directory, so IT Operations applies their removals."
  }
}

run "privileged_and_operator_access_is_reviewed_more_often" {
  command = plan

  assert {
    condition     = alltrue([for k, r in msgraph_resource.access_review : r.body.settings.recurrence.pattern.interval == 3 if !startswith(k, "team-members|")])
    error_message = "Privileged, operator, and outside party access is reviewed each quarter."
  }
  assert {
    condition     = alltrue([for k, r in msgraph_resource.access_review : r.body.settings.recurrence.pattern.interval == 6 if startswith(k, "team-members|")])
    error_message = "Team members are reviewed each half year."
  }
  assert {
    condition     = msgraph_resource.access_review["operators|uas-operator|0"].body.reviewers[0].query == "/groups/00000000-0000-0000-0000-00000000a503/transitiveMembers"
    error_message = "Fleet Operations' operations lead reviews the operators."
  }
}
