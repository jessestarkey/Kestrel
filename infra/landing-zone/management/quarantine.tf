# The quarantine for cloud resources stood up outside KESTREL's provisioning path. NE-3.7.2.
#
# A Tier 0 administrator sets the tenant's default management group for new subscriptions
# to this group, so a subscription created or moved in without the landing zone lands here.
# Its one policy denies every resource, so nothing can run in it until the Platform Team
# enrolls the subscription under the KESTREL management group or cancels it. The group's
# name leaves out "kestrel", so the unsanctioned subscription query still reports what lands
# here. infra/network/attack-surface.yaml records the tenant settings this relies on.

resource "azurerm_management_group" "quarantine" {
  name                       = "quarantine-unsanctioned"
  display_name               = "Quarantine for unsanctioned subscriptions"
  parent_management_group_id = var.tenant_root_management_group_id
}

resource "azurerm_policy_definition" "quarantine_deny_all" {
  name                = "quarantine-deny-all"
  policy_type         = "Custom"
  mode                = "All"
  display_name        = "Deny every resource in a quarantined subscription"
  description         = "NE-3.7.2. A subscription here came in outside KESTREL's landing zone."
  management_group_id = azurerm_management_group.quarantine.id
  policy_rule = jsonencode({
    if   = { field = "type", like = "*" }
    then = { effect = "deny" }
  })
}

resource "azurerm_management_group_policy_assignment" "quarantine_deny_all" {
  name                 = "quarantine-deny-all"
  display_name         = "Deny every resource in a quarantined subscription"
  policy_definition_id = azurerm_policy_definition.quarantine_deny_all.id
  management_group_id  = azurerm_management_group.quarantine.id
  enforce              = true
}
