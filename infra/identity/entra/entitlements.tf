# Access to the VDI host pools, the one cloud-only resource a user role needs. Each pool's
# Entra group is granted only through an access package: members of the bundles that may
# use the pool request it with a justification, the pool's approver group decides, the
# assignment lasts 180 days, and the approvers review every member each quarter, removing
# anyone left undecided. The pools and bundles come from infra/identity/entitlements.yaml,
# which check_entitlements.py holds this root to. ID-1.7.1 and ID-1.7.2.

resource "azuread_group" "vdi" {
  for_each                = var.vdi_access
  display_name            = "KESTREL VDI ${title(each.key)} Pool Users"
  description             = "Members may sign in to the ${each.key} VDI host pool. Granted only through its access package."
  security_enabled        = true
  prevent_duplicate_names = true
}

resource "azuread_access_package_catalog" "vdi" {
  display_name       = "KESTREL VDI Host Pools"
  description        = "Access to each VDI host pool, requested and approved under the AMP"
  externally_visible = false
}

resource "azuread_access_package_resource_catalog_association" "vdi" {
  for_each               = var.vdi_access
  catalog_id             = azuread_access_package_catalog.vdi.id
  resource_origin_id     = azuread_group.vdi[each.key].object_id
  resource_origin_system = "AadGroup"
}

resource "azuread_access_package" "vdi" {
  for_each     = var.vdi_access
  catalog_id   = azuread_access_package_catalog.vdi.id
  display_name = "VDI ${title(each.key)} Pool"
  description  = "Sign-in to the ${each.key} VDI host pool"
}

resource "azuread_access_package_resource_package_association" "vdi" {
  for_each                        = var.vdi_access
  access_package_id               = azuread_access_package.vdi[each.key].id
  catalog_resource_association_id = azuread_access_package_resource_catalog_association.vdi[each.key].id
}

resource "azuread_access_package_assignment_policy" "vdi" {
  for_each          = var.vdi_access
  access_package_id = azuread_access_package.vdi[each.key].id
  display_name      = "Approved members of the ${each.key} pool's bundles"
  description       = "Requests from the bundles entitlements.yaml names, approved by the pool's approver"
  duration_in_days  = 180

  requestor_settings {
    scope_type        = "SpecificDirectorySubjects"
    requests_accepted = true

    dynamic "requestor" {
      for_each = each.value.requestor_group_ids
      content {
        object_id    = requestor.value
        subject_type = "groupMembers"
      }
    }
  }

  approval_settings {
    approval_required                = true
    requestor_justification_required = true

    approval_stage {
      approval_timeout_in_days        = 14
      approver_justification_required = true

      primary_approver {
        object_id    = each.value.approver_group_id
        subject_type = "groupMembers"
      }
    }
  }

  assignment_review_settings {
    enabled                         = true
    review_frequency                = "quarterly"
    duration_in_days                = 14
    review_type                     = "Reviewers"
    access_review_timeout_behavior  = "removeAccess"
    approver_justification_required = true

    reviewer {
      object_id    = each.value.approver_group_id
      subject_type = "groupMembers"
    }
  }
}

output "vdi_pool_group_ids" {
  description = "Each pool's user group, which the VDI root grants Desktop Virtualization User on that pool's desktop. NE-2.7.4."
  value       = { for k, g in azuread_group.vdi : k => g.object_id }
}
