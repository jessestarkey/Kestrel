# KESTREL's guardrails as Azure Policy, defined once at the KESTREL management group
# and assigned there, so every spoke subscription beneath it inherits them. The rules
# themselves live as JSON under infra/policy/azure, where CI checks them.

locals {
  definitions = {
    for f in fileset(var.policy_dir, "definitions/*.json") :
    jsondecode(file("${var.policy_dir}/${f}")).name => jsondecode(file("${var.policy_dir}/${f}")).properties
  }
  initiatives = {
    for f in fileset(var.policy_dir, "initiatives/*.json") :
    jsondecode(file("${var.policy_dir}/${f}")).name => jsondecode(file("${var.policy_dir}/${f}")).properties
  }
}

resource "azurerm_policy_definition" "this" {
  for_each            = local.definitions
  name                = each.key
  display_name        = each.value.displayName
  description         = each.value.description
  policy_type         = "Custom"
  mode                = each.value.mode
  management_group_id = var.management_group_id
  metadata            = jsonencode(each.value.metadata)
  parameters          = jsonencode(each.value.parameters)
  policy_rule         = jsonencode(each.value.policyRule)
}

resource "azurerm_policy_set_definition" "this" {
  for_each            = local.initiatives
  name                = each.key
  display_name        = each.value.displayName
  description         = each.value.description
  policy_type         = "Custom"
  management_group_id = var.management_group_id
  metadata            = jsonencode(each.value.metadata)
  parameters          = length(each.value.parameters) > 0 ? jsonencode(each.value.parameters) : null

  dynamic "policy_definition_reference" {
    for_each = each.value.policyDefinitions
    content {
      reference_id         = policy_definition_reference.value.policyDefinitionReferenceId
      policy_definition_id = azurerm_policy_definition.this[policy_definition_reference.value.policyDefinitionName].id
      parameter_values     = length(policy_definition_reference.value.parameters) > 0 ? jsonencode(policy_definition_reference.value.parameters) : null
    }
  }
}

# Management group assignment names are limited to 24 characters.
resource "azurerm_management_group_policy_assignment" "this" {
  for_each             = var.assignments
  name                 = each.key
  display_name         = azurerm_policy_set_definition.this[each.value.initiative].display_name
  management_group_id  = var.management_group_id
  policy_definition_id = azurerm_policy_set_definition.this[each.value.initiative].id
  location             = var.location
  parameters           = length(each.value.parameters) > 0 ? jsonencode({ for k, v in each.value.parameters : k => { value = v } }) : null
  enforce              = true

  non_compliance_message {
    content = "Blocked by the KESTREL baseline. See the CMP, or request an exception through the policy exception process."
  }
}
