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

  dynamic "identity" {
    for_each = each.value.identity ? [1] : []
    content {
      type = "SystemAssigned"
    }
  }

  non_compliance_message {
    content = "Blocked by the KESTREL baseline. See the CMP, or request an exception through the policy exception process."
  }
}

locals {
  assignment_roles = merge([for a, v in var.assignments : { for r in v.roles : "${a}/${r}" => { assignment = a, role = r } }]...)
  remediations = merge([for a, v in var.assignments : v.remediate ? {
    for ref in local.initiatives[v.initiative].policyDefinitions : "${a}/${ref.policyDefinitionReferenceId}" => { assignment = a, reference = ref.policyDefinitionReferenceId }
  } : {}]...)
}

# The roles a deployIfNotExists definition names, granted to its assignment's identity
# across the management group.
resource "azurerm_role_assignment" "policy" {
  for_each           = local.assignment_roles
  scope              = var.management_group_id
  role_definition_id = "/providers/Microsoft.Authorization/roleDefinitions/${each.value.role}"
  principal_id       = azurerm_management_group_policy_assignment.this[each.value.assignment].identity[0].principal_id
  principal_type     = "ServicePrincipal"
}

# Remediation brings resources that existed before the assignment into line.
resource "azurerm_management_group_policy_remediation" "this" {
  for_each                       = local.remediations
  name                           = replace(each.key, "/", "-")
  management_group_id            = var.management_group_id
  policy_assignment_id           = azurerm_management_group_policy_assignment.this[each.value.assignment].id
  policy_definition_reference_id = each.value.reference
}
