# Tests for the management group's policy baseline, against a mock provider and the real
# policy files in infra/policy/azure. Run from infra/landing-zone/management: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_policy_set_definition" {
    defaults = { id = "/providers/Microsoft.Management/managementGroups/kestrel/providers/Microsoft.Authorization/policySetDefinitions/kestrel" }
  }
  mock_resource "azurerm_policy_definition" {
    defaults = { id = "/providers/Microsoft.Management/managementGroups/kestrel/providers/Microsoft.Authorization/policyDefinitions/kestrel" }
  }
  mock_resource "azurerm_management_group_policy_assignment" {
    defaults = { id = "/providers/Microsoft.Management/managementGroups/kestrel/providers/Microsoft.Authorization/policyAssignments/kestrel" }
  }
}

variables {
  subscription_id     = "00000000-0000-0000-0000-000000000004"
  management_group_id = "/providers/Microsoft.Management/managementGroups/kestrel"
  state_passphrase    = "test-only-passphrase"
}

run "every_initiative_is_assigned_at_the_management_group" {
  command = plan

  assert {
    condition     = length(module.policy_baseline.assignment_ids) == 4
    error_message = "The secure configuration, cryptographic, encryption at rest, and logging initiatives are all assigned."
  }
}

run "the_logging_assignment_can_deploy_and_remediate" {
  command = plan

  assert {
    condition     = length(module.policy_baseline.logging_remediations) == length(jsondecode(file("${path.module}/../../policy/azure/initiatives/kestrel-resource-logging.json")).properties.policyDefinitions)
    error_message = "Every logging definition has a remediation task, so resources from before the assignment are brought into line."
  }
  assert {
    condition     = length(module.policy_baseline.role_assignments) == 3
    error_message = "The logging assignment's identity holds only the three roles its definitions name."
  }
}
