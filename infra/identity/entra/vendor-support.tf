# Vendor accounts reach only the vendor desktop. ID-4.7.2, from ../vendor-support.yaml
# under AMP Section 12.
#
# A vendor engineer's device only displays a session host in the vendor pool, which
# KESTREL builds and hardens. This policy blocks a vendor account from every cloud
# resource except the apps that open that desktop, so no vendor session starts from the
# vendor's own device. The vendor sign-in policy in authentication.tf still requires the
# ECA certificate strength for the desktop itself.

locals {
  vendor_support = yamldecode(file("${path.module}/../vendor-support.yaml"))
}

resource "azuread_conditional_access_policy" "vendor_desktop_only" {
  display_name = "KESTREL vendors reach only the vendor desktop"
  state        = var.policy_state

  conditions {
    client_app_types = ["all"]
    applications {
      included_applications = ["All"]
      excluded_applications = [for a in local.vendor_support.path.vendor_apps_allowed : a.app_id]
    }
    users {
      included_groups = [var.sign_in_groups["vendor_users"]]
      excluded_groups = [azuread_group.break_glass.object_id]
    }
  }

  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}
