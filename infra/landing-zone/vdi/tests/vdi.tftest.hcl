# Tests for the VDI host pools, against a mock provider so they need no tenant.
# Run from infra/landing-zone/vdi: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_virtual_desktop_host_pool" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-pools/providers/Microsoft.DesktopVirtualization/hostPools/hp-kestrel" }
  }
  mock_resource "azurerm_virtual_desktop_application_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-pools/providers/Microsoft.DesktopVirtualization/applicationGroups/dag-kestrel" }
  }
  mock_resource "azurerm_virtual_desktop_workspace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-pools/providers/Microsoft.DesktopVirtualization/workspaces/ws-kestrel" }
  }
  mock_resource "azurerm_network_interface" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-pools/providers/Microsoft.Network/networkInterfaces/nic-avd" }
  }
  mock_resource "azurerm_windows_virtual_machine" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-pools/providers/Microsoft.Compute/virtualMachines/avd" }
  }
  mock_resource "azurerm_virtual_desktop_host_pool_registration_info" {
    defaults = { token = "test-only-token" }
  }
}

variables {
  state_passphrase            = "test-only-passphrase"
  session_host_build_password = "Test-only-passw0rd"
  registration_expires        = "2028-07-01T06:00:00Z"
}

run "every_pool_is_private" {
  command = plan

  assert {
    condition     = alltrue([for p in azurerm_virtual_desktop_host_pool.pool : p.public_network_access == "Disabled"])
    error_message = "Every host pool refuses public network access."
  }
  assert {
    condition     = !azurerm_virtual_desktop_workspace.kestrel.public_network_access_enabled
    error_message = "The workspace refuses public network access."
  }
  assert {
    condition     = length(azurerm_private_endpoint.connection) == length(azurerm_virtual_desktop_host_pool.pool) && length(azurerm_private_endpoint.workspace) == 2
    error_message = "Each pool has a connection endpoint, and the workspace has its feed and global endpoints."
  }
  assert {
    condition     = alltrue([for e in concat(values(azurerm_private_endpoint.connection), values(azurerm_private_endpoint.workspace)) : endswith(e.subnet_id, "/subnets/snet-vdi-brokers")])
    error_message = "Every endpoint sits in the DMZ's VDI broker subnet."
  }
}

run "nothing_but_display_and_sign_in_crosses" {
  command = plan

  assert {
    condition     = alltrue([for p in azurerm_virtual_desktop_host_pool.pool : strcontains(p.custom_rdp_properties, "redirectclipboard:i:0;") && strcontains(p.custom_rdp_properties, "drivestoredirect:s:;") && strcontains(p.custom_rdp_properties, "usbdevicestoredirect:s:;") && strcontains(p.custom_rdp_properties, "redirectprinters:i:0;")])
    error_message = "Clipboard, drive, USB, and printer redirection stay off in every pool."
  }
  assert {
    condition     = alltrue([for p in azurerm_virtual_desktop_host_pool.pool : strcontains(p.custom_rdp_properties, "redirectsmartcards:i:1;")])
    error_message = "The smart card still reaches the desktop, for CAC sign-in."
  }
}

run "session_hosts_sit_in_their_own_pool_subnet_on_dedicated_hosts" {
  command = plan

  assert {
    condition     = alltrue([for k, n in azurerm_network_interface.host : endswith(n.ip_configuration[0].subnet_id, "/subnets/snet-pool-${split("-", k)[0]}")])
    error_message = "Each session host sits in its own pool's subnet."
  }
  assert {
    condition     = alltrue([for v in azurerm_windows_virtual_machine.host : v.dedicated_host_group_id == var.host_group_id && v.secure_boot_enabled && v.vtpm_enabled && v.encryption_at_host_enabled])
    error_message = "Session hosts run on the dedicated hosts with Trusted Launch and encryption at host."
  }
  assert {
    condition     = alltrue([for v in azurerm_windows_virtual_machine.host : v.os_disk[0].disk_encryption_set_id == var.disk_encryption_set_id])
    error_message = "Session host disks use the desktop disk key."
  }
  assert {
    condition     = alltrue([for k, v in azurerm_windows_virtual_machine.host : startswith(v.name, "avd-plat-") if startswith(k, "platform-")])
    error_message = "Platform hosts keep the avd-plat- prefix the Tier 1 device filter matches."
  }
}

run "a_pool_without_its_group_is_refused" {
  command = plan

  variables {
    pool_user_group_ids = { platform = "00000000-0000-0000-0000-00000000a051" }
  }
  expect_failures = [var.pool_user_group_ids]
}

run "every_pool_and_the_workspace_report_their_sessions" {
  command = plan

  assert {
    condition     = length(azurerm_monitor_diagnostic_setting.pool) == length(azurerm_virtual_desktop_host_pool.pool) && alltrue([for k, d in azurerm_monitor_diagnostic_setting.pool : d.log_analytics_workspace_id == var.log_analytics_workspace_id])
    error_message = "Every host pool sends its diagnostics to the security workspace."
  }
  assert {
    condition     = alltrue([for d in azurerm_monitor_diagnostic_setting.pool : contains([for l in d.enabled_log : l.category], "Connection") && contains([for l in d.enabled_log : l.category], "HostRegistration") && contains([for l in d.enabled_log : l.category], "Error")])
    error_message = "Every host pool reports connections, errors, and host registrations."
  }
  assert {
    condition     = contains([for l in azurerm_monitor_diagnostic_setting.workspace.enabled_log : l.category], "Feed")
    error_message = "The workspace reports feed requests."
  }
  assert {
    condition     = alltrue([for k, v in azurerm_windows_virtual_machine.host : can(regex("^avd-[a-z]{2,4}-[0-9]{2}$", v.name))])
    error_message = "Session host names match the pattern the unknown host detection expects."
  }
}
