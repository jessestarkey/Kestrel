# KESTREL's VDI host pools, in the VDI subscription. NE-2.7.1, NE-2.7.4, NE-2.7.6, and
# NE-2.7.7, from infra/network/remote-access.yaml under CMP Section 10.
#
# Each pool is a pooled Azure Virtual Desktop host pool with one desktop application
# group, its own subnet, and its own Entra group. The host pools and the workspace refuse
# public network access, so a user reaches them only through their private endpoints in
# the DMZ's VDI broker subnet, behind the Boundary Cloud Access Point and the hub. The
# session hosts run on the VDI spoke's dedicated hosts from the gallery's hardened image,
# with Trusted Launch and the desktop disk key, and every pool takes the same RDP
# properties: display, input, and the sign-in smart card or key, and nothing else.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

locals {
  access = yamldecode(file("${path.module}/../../network/remote-access.yaml"))
  pools  = local.access.host_pools
  rdp    = join("", [for k, v in local.access.rdp_properties : "${k}:${v};"])

  # One entry per session host, named so the platform pool's hosts match the Tier 1
  # administrator device filter in infra/identity/privileged.yaml.
  hosts = merge([for p, cfg in local.pools : {
    for i in range(cfg.session_hosts) : "${p}-${i + 1}" => { pool = p, name = format("avd-%s-%02d", substr(p, 0, 4), i + 1) }
  }]...)
}

resource "azurerm_resource_group" "vdi" {
  name     = "rg-vdi-pools"
  location = var.location
  tags     = var.tags
}

resource "azurerm_virtual_desktop_host_pool" "pool" {
  for_each                 = local.pools
  name                     = "hp-kestrel-${each.key}"
  location                 = var.location
  resource_group_name      = azurerm_resource_group.vdi.name
  type                     = "Pooled"
  load_balancer_type       = "BreadthFirst"
  maximum_sessions_allowed = each.value.max_sessions
  friendly_name            = "KESTREL ${each.key} desktops"
  description              = each.value.people
  start_vm_on_connect      = false
  validate_environment     = false
  preferred_app_group_type = "Desktop"
  custom_rdp_properties    = local.rdp
  public_network_access    = local.access.private_access.host_pool_public_network_access
  tags                     = var.tags
}

resource "azurerm_virtual_desktop_application_group" "desktop" {
  for_each            = local.pools
  name                = "dag-kestrel-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.vdi.name
  type                = "Desktop"
  host_pool_id        = azurerm_virtual_desktop_host_pool.pool[each.key].id
  friendly_name       = "KESTREL ${each.key} desktop"
  tags                = var.tags
}

resource "azurerm_virtual_desktop_workspace" "kestrel" {
  name                          = "ws-kestrel"
  location                      = var.location
  resource_group_name           = azurerm_resource_group.vdi.name
  friendly_name                 = "KESTREL"
  public_network_access_enabled = local.access.private_access.workspace_public_network_access
  tags                          = var.tags
}

resource "azurerm_virtual_desktop_workspace_application_group_association" "desktop" {
  for_each             = local.pools
  workspace_id         = azurerm_virtual_desktop_workspace.kestrel.id
  application_group_id = azurerm_virtual_desktop_application_group.desktop[each.key].id
}

# Each pool's users are the group its access package grants, built by the Entra root.
resource "azurerm_role_assignment" "pool_users" {
  for_each             = local.pools
  scope                = azurerm_virtual_desktop_application_group.desktop[each.key].id
  role_definition_name = "Desktop Virtualization User"
  principal_id         = var.pool_user_group_ids[each.key]
  principal_type       = "Group"
}

# Private endpoints in the DMZ's VDI broker subnet: one connection endpoint per pool, the
# workspace's feed, and the single global discovery endpoint.
resource "azurerm_private_endpoint" "connection" {
  for_each            = local.pools
  name                = "pe-hp-kestrel-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.vdi.name
  subnet_id           = var.broker_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "hp-kestrel-${each.key}"
    private_connection_resource_id = azurerm_virtual_desktop_host_pool.pool[each.key].id
    subresource_names              = ["connection"]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "wvd"
    private_dns_zone_ids = [var.private_dns_zone_ids.wvd]
  }
}

resource "azurerm_private_endpoint" "workspace" {
  for_each            = toset(["feed", "global"])
  name                = "pe-ws-kestrel-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.vdi.name
  subnet_id           = var.broker_subnet_id
  tags                = var.tags

  private_service_connection {
    name                           = "ws-kestrel-${each.key}"
    private_connection_resource_id = azurerm_virtual_desktop_workspace.kestrel.id
    subresource_names              = [each.key]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "wvd-${each.key}"
    private_dns_zone_ids = [each.key == "global" ? var.private_dns_zone_ids.wvd_global : var.private_dns_zone_ids.wvd]
  }
}

resource "azurerm_virtual_desktop_host_pool_registration_info" "pool" {
  for_each        = local.pools
  hostpool_id     = azurerm_virtual_desktop_host_pool.pool[each.key].id
  expiration_date = var.registration_expires
}

# The session hosts. Each sits in its own pool's subnet, so the rule base admits one
# pool without the others (POAM-2028-001).
resource "azurerm_network_interface" "host" {
  for_each            = local.hosts
  name                = "nic-${each.value.name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.vdi.name
  tags                = var.tags

  ip_configuration {
    name                          = "primary"
    subnet_id                     = "${var.spoke_vnet_id}/subnets/snet-pool-${each.value.pool}"
    private_ip_address_allocation = "Dynamic"
  }
}

resource "azurerm_windows_virtual_machine" "host" {
  for_each                = local.hosts
  name                    = each.value.name
  location                = var.location
  resource_group_name     = azurerm_resource_group.vdi.name
  size                    = var.session_host_size
  dedicated_host_group_id = var.host_group_id
  network_interface_ids   = [azurerm_network_interface.host[each.key].id]
  source_image_id         = var.image_id
  license_type            = "Windows_Client"
  # Windows LAPS takes over this account after the build, as on every Windows host.
  admin_username             = "kestrel-build"
  admin_password             = var.session_host_build_password
  secure_boot_enabled        = true
  vtpm_enabled               = true
  encryption_at_host_enabled = true
  tags                       = merge(var.tags, { pool = each.value.pool })

  os_disk {
    caching                = "ReadWrite"
    storage_account_type   = "Premium_LRS"
    disk_encryption_set_id = var.disk_encryption_set_id
  }

  identity {
    type = "SystemAssigned"
  }
}

# Joins each host to Entra ID, so users sign in with their CAC through single sign-on.
resource "azurerm_virtual_machine_extension" "entra_join" {
  for_each                   = local.hosts
  name                       = "AADLoginForWindows"
  virtual_machine_id         = azurerm_windows_virtual_machine.host[each.key].id
  publisher                  = "Microsoft.Azure.ActiveDirectory"
  type                       = "AADLoginForWindows"
  type_handler_version       = "2.0"
  auto_upgrade_minor_version = true
}

# Installs the desktop agent from Artifactory's mirror over F51 and registers the host
# with its pool. The token is a protected setting, so it never appears in the VM's model.
resource "azurerm_virtual_machine_extension" "register" {
  for_each                   = local.hosts
  name                       = "register-session-host"
  virtual_machine_id         = azurerm_windows_virtual_machine.host[each.key].id
  publisher                  = "Microsoft.Compute"
  type                       = "CustomScriptExtension"
  type_handler_version       = "1.10"
  auto_upgrade_minor_version = true
  depends_on                 = [azurerm_virtual_machine_extension.entra_join]

  protected_settings = jsonencode({
    commandToExecute = "powershell -ExecutionPolicy Bypass -NoProfile -Command \"$ErrorActionPreference='Stop'; foreach ($m in 'RDAgent','RDAgentBootLoader') { Invoke-WebRequest -UseBasicParsing -Uri '${var.agent_source}/' + $m + '.msi' -OutFile ($env:TEMP + '\\' + $m + '.msi') }; Start-Process msiexec -Wait -ArgumentList '/i', ($env:TEMP + '\\RDAgent.msi'), '/quiet', 'REGISTRATIONTOKEN=${azurerm_virtual_desktop_host_pool_registration_info.pool[each.value.pool].token}'; Start-Process msiexec -Wait -ArgumentList '/i', ($env:TEMP + '\\RDAgentBootLoader.msi'), '/quiet'\""
  })
}

output "host_pool_ids" {
  value = { for k, p in azurerm_virtual_desktop_host_pool.pool : k => p.id }
}

output "session_host_names" {
  description = "Each session host's name, by pool."
  value       = { for k, h in local.hosts : k => h.name }
}

# Monitoring, NE-2.7.6. Every host pool and the workspace send the register's categories
# to the security workspace. The categories are written out so the log routing check can
# read them, and check_remote_access.py holds them to the register. Desktop Virtualization always writes its own tables, the WVD
# tables, which the workspace exports to Splunk.
resource "azurerm_monitor_diagnostic_setting" "pool" {
  for_each                   = local.pools
  name                       = "to-security-logging"
  target_resource_id         = azurerm_virtual_desktop_host_pool.pool[each.key].id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "Checkpoint"
  }
  enabled_log {
    category = "Error"
  }
  enabled_log {
    category = "Management"
  }
  enabled_log {
    category = "Connection"
  }
  enabled_log {
    category = "HostRegistration"
  }
  enabled_log {
    category = "NetworkData"
  }
  enabled_log {
    category = "SessionHostManagement"
  }
}

resource "azurerm_monitor_diagnostic_setting" "workspace" {
  name                       = "to-security-logging"
  target_resource_id         = azurerm_virtual_desktop_workspace.kestrel.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "Checkpoint"
  }
  enabled_log {
    category = "Error"
  }
  enabled_log {
    category = "Management"
  }
  enabled_log {
    category = "Feed"
  }
}
