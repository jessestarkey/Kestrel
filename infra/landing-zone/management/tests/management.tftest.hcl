# Tests for the management group's policy baseline, against a mock provider and the real
# policy files in infra/policy/azure. Run from infra/landing-zone/management: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_management_group" {
    defaults = { id = "/providers/Microsoft.Management/managementGroups/quarantine-unsanctioned" }
  }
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

# CMP Section 4: tags were audited in Phase 1 and are denied from Phase 2.
run "missing_tags_are_denied_in_phase_2" {
  command = plan

  assert {
    condition     = var.tag_effect == "Deny"
    error_message = "From Phase 2 the required tags policy denies, as CMP Section 4 sets."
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

run "no_azure_role_is_standing" {
  command = plan

  assert {
    condition     = alltrue([for p in azurerm_role_management_policy.management_group : p.eligible_assignment_rules[0].expiration_required && p.active_assignment_rules[0].expiration_required && p.activation_rules[0].require_multifactor_authentication])
    error_message = "Every Azure role assignment expires, and every activation needs a fresh certificate sign-in."
  }
  assert {
    condition     = azurerm_role_management_policy.management_group["Owner"].activation_rules[0].maximum_duration == "PT1H" && azurerm_role_management_policy.management_group["Owner"].activation_rules[0].require_approval
    error_message = "Owner is Tier 0: one hour, with approval."
  }
  assert {
    condition     = azurerm_role_management_policy.management_group["Contributor"].activation_rules[0].maximum_duration == "PT4H"
    error_message = "Contributor is Tier 1: four hours."
  }
}

run "only_tier0_is_eligible_to_administer_the_tenant" {
  command = plan

  variables {
    tier0_approver_group_object_id = "00000000-0000-0000-0000-00000000a200"
  }

  assert {
    condition     = length(azurerm_pim_eligible_role_assignment.tenant) == 2 && alltrue([for v in azurerm_pim_eligible_role_assignment.tenant : v.principal_id == "00000000-0000-0000-0000-00000000a200"])
    error_message = "Only the Tier 0 group is eligible for Owner and User Access Administrator at the management group."
  }
  assert {
    condition     = alltrue([for v in azurerm_pim_eligible_role_assignment.tenant : v.schedule[0].expiration[0].duration_days == 90])
    error_message = "Tenant eligibility lapses with the 90-day privileged access review."
  }
  assert {
    condition     = alltrue([for k, v in azurerm_role_assignment.tenant_read : !strcontains(k, "Contributor") && !strcontains(k, "Owner")])
    error_message = "Standing assignments at the management group are read roles only."
  }
}

run "the_landing_zone_runner_can_grant_only_the_delegate_roles" {
  command = plan

  assert {
    condition     = azurerm_role_assignment.landing_zone_delegate.condition_version == "2.0" && strcontains(azurerm_role_assignment.landing_zone_delegate.condition, "e147488a-f6f5-4113-8e2d-b22465e65bf6") && !strcontains(azurerm_role_assignment.landing_zone_delegate.condition, "8e3af657-a8ff-443c-a75c-2fe8c4bcb635")
    error_message = "The runner's delegate role is limited to the deploy register's roles, and never Owner."
  }

  assert {
    condition     = azurerm_role_assignment.landing_zone_contributor.scope == var.management_group_id && azurerm_role_assignment.landing_zone_state.role_definition_name == "Storage Blob Data Contributor"
    error_message = "The runner holds Contributor at the management group and data access to the pipeline state account only."
  }
}

# NE-3.7.2. A subscription that lands outside the KESTREL management group can run nothing.
run "unsanctioned_subscriptions_land_in_a_deny_all_quarantine" {
  command = plan

  assert {
    condition     = azurerm_management_group.quarantine.parent_management_group_id == var.tenant_root_management_group_id && !strcontains(azurerm_management_group.quarantine.name, "kestrel")
    error_message = "The quarantine sits under the tenant root, and its name leaves out kestrel so the unsanctioned subscription query still reports it."
  }
  assert {
    condition     = jsondecode(azurerm_policy_definition.quarantine_deny_all.policy_rule).then.effect == "deny" && jsondecode(azurerm_policy_definition.quarantine_deny_all.policy_rule).if.like == "*"
    error_message = "The quarantine's policy denies every resource type."
  }
  assert {
    condition     = azurerm_management_group_policy_assignment.quarantine_deny_all.enforce
    error_message = "The deny policy is enforced, not audited."
  }
}
