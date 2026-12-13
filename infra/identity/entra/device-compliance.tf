# Intune compliance policies for KESTREL's own devices. DI-4.1.3 and DI-4.1.5, under CMP
# Section 5 and infra/endpoint/device-compliance.yaml.
#
# The privileged Conditional Access filters require device.isCompliant, which only Intune
# sets. Each device class gets a dynamic device group and a Windows compliance policy
# that blocks at once when any setting fails. The workstations' policy also requires
# Configuration Manager's own baseline result, so CMP Section 5's checks stay there.
# Compliance policies use Graph beta, which holds the Configuration Manager and Defender
# settings v1.0 lacks.

locals {
  devices = yamldecode(file("${path.module}/../../endpoint/device-compliance.yaml"))
}

resource "azuread_group" "compliance_devices" {
  for_each         = local.devices.device_classes
  display_name     = each.value.group
  description      = each.value.description
  security_enabled = true
  types            = ["DynamicMembership"]

  dynamic_membership {
    enabled = true
    rule    = each.value.membership_rule
  }
}

resource "msgraph_resource" "compliance_policy" {
  for_each    = local.devices.device_classes
  url         = "deviceManagement/deviceCompliancePolicies"
  api_version = "beta"

  body = merge(each.value.intune, {
    "@odata.type" = "#microsoft.graph.windows10CompliancePolicy"
    displayName   = "KESTREL ${each.value.group} compliance"
    description   = each.value.description
    # Graph requires exactly one block action, and zero hours blocks a failing device at once.
    scheduledActionsForRule = [{
      ruleName = "PasswordRequired"
      scheduledActionConfigurations = [{
        actionType       = "block"
        gracePeriodHours = 0
      }]
    }]
  })
}

resource "msgraph_resource_action" "compliance_assignment" {
  for_each     = local.devices.device_classes
  resource_url = "deviceManagement/deviceCompliancePolicies/${msgraph_resource.compliance_policy[each.key].id}"
  action       = "assign"
  method       = "POST"
  api_version  = "beta"

  body = {
    assignments = [{
      target = {
        "@odata.type" = "#microsoft.graph.groupAssignmentTarget"
        groupId       = azuread_group.compliance_devices[each.key].object_id
      }
    }]
  }
}
