# KESTREL's Entra ID segmentation. ID-1.3.2.
#
# Each team's identities sit in their own administrative unit, mirroring its OU in
# Active Directory, so account administration can be delegated one team at a time.
# IT Operations administers team and external accounts. Tier 0 identities sit in an
# administrative unit only the Tier 0 administrators can manage, so a compromised
# account administrator cannot reach the accounts that control the directory itself.
#
# Users and role groups are synchronized from Active Directory and placed in their
# unit by the enrollment process (ID-1.1). The groups below are cloud-only because
# Entra ID allows only cloud groups to hold directory roles.

provider "azuread" {
  environment = "usgovernment"
  tenant_id   = var.tenant_id
}

resource "azuread_administrative_unit" "team" {
  for_each                  = var.units
  display_name              = "KESTREL ${each.key}"
  description               = each.value.description
  hidden_membership_enabled = each.value.hidden
}

# The directory roles used below must be activated in the tenant before they can be scoped.
resource "azuread_directory_role" "this" {
  for_each     = toset(["User Administrator", "Groups Administrator", "Authentication Administrator"])
  display_name = each.value
}

resource "azuread_group" "admins" {
  for_each                = var.admin_groups
  display_name            = each.key
  description             = each.value
  security_enabled        = true
  assignable_to_role      = true
  prevent_duplicate_names = true
}

locals {
  # Every unit's account roles, scoped to that unit. Tier 0 goes only to its own administrators.
  grants = merge([
    for unit, u in var.units : {
      for role in ["User Administrator", "Groups Administrator", "Authentication Administrator"] :
      "${unit}/${role}" => { unit = unit, role = role, group = u.administered_by }
    }
  ]...)
}

resource "azuread_administrative_unit_role_member" "scoped" {
  for_each                      = local.grants
  role_object_id                = azuread_directory_role.this[each.value.role].object_id
  administrative_unit_object_id = azuread_administrative_unit.team[each.value.unit].object_id
  member_object_id              = azuread_group.admins[each.value.group].object_id
}

output "administrative_units" {
  value = { for k, v in azuread_administrative_unit.team : k => v.object_id }
}
