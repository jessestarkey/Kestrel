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

# KESTREL's identities live in a Microsoft 365 DoD tenant, which is the L5 cloud.
# The landing zone's azurerm "usgovernment" stays as it is, because the IL5 Azure
# regions are part of Azure Government. Only the tenant's Entra and Graph endpoints
# differ, so this provider and the msgraph provider in tenant.tf name usgovernmentl5.
provider "azuread" {
  environment = "usgovernmentl5"
  tenant_id   = var.tenant_id
}

resource "azuread_administrative_unit" "team" {
  for_each                  = var.units
  display_name              = "KESTREL ${each.key}"
  description               = each.value.description
  hidden_membership_enabled = each.value.hidden
}

# The privileged role baseline, ../roles.yaml. ID-4.1.1 and ID-4.1.3.
locals {
  roles      = yamldecode(file("${path.module}/../roles.yaml"))
  unit_roles = [for r in local.roles.unit_scoped_roles : trimprefix(r, "entra/")]
  # Microsoft's published template ID for each adopted directory role.
  template_ids = { for r in local.roles.platform_roles.entra : r.role => r.id if r.adopted }
  # Every directory role a group this root builds holds, outside the unit-scoped set.
  tenant_roles = merge([
    for g in local.roles.groups : {
      for r in g.roles : "${g.group}|${trimprefix(r, "entra/")}" => { group = g.group, role = trimprefix(r, "entra/") }
      if startswith(r, "entra/") && !contains(local.roles.unit_scoped_roles, r) && contains(keys(var.admin_groups), g.group)
    }
  ]...)
}

# The directory roles used below must be activated in the tenant before they can be assigned.
resource "azuread_directory_role" "this" {
  for_each     = toset(concat(local.unit_roles, [for v in values(local.tenant_roles) : v.role]))
  display_name = each.value
}

# Tenant-wide directory roles, held by role-assignable groups. Membership of each group is
# eligible only and activated through PIM for Groups (privileged.tf), apart from the
# Security Team's read group.
resource "azuread_directory_role_assignment" "tenant" {
  for_each            = local.tenant_roles
  role_id             = local.template_ids[each.value.role]
  principal_object_id = azuread_group.admins[each.value.group].object_id
  depends_on          = [azuread_directory_role.this]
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
      for role in local.unit_roles :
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
