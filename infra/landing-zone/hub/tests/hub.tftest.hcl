# Tests for the cloud hub, against a mock provider so they need no tenant.
# Run from infra/landing-zone/hub: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_virtual_network" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/virtualNetworks/vnet-hub" }
  }
  mock_resource "azurerm_subnet" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/virtualNetworks/vnet-hub/subnets/trust" }
  }
  mock_resource "azurerm_lb" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/loadBalancers/lb-hub-firewalls" }
  }
  mock_resource "azurerm_lb_backend_address_pool" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/loadBalancers/lb-hub-firewalls/backendAddressPools/firewall-trust" }
  }
  mock_resource "azurerm_lb_probe" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/loadBalancers/lb-hub-firewalls/probes/firewall-health" }
  }
  mock_resource "azurerm_network_interface" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/networkInterfaces/nic" }
  }
  mock_resource "azurerm_dedicated_host_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-hosts/providers/Microsoft.Compute/hostGroups/hg-hub-zone1" }
  }
  mock_resource "azurerm_key_vault" {
    defaults = {
      id        = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-hub"
      vault_uri = "https://kv-kestrel-hub.vault.usgovcloudapi.net/"
    }
  }
  mock_resource "azurerm_role_definition" {
    defaults = { role_definition_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000100/providers/Microsoft.Authorization/roleDefinitions/11111111-1111-1111-1111-111111111111" }
  }
  mock_resource "azurerm_disk_encryption_set" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Compute/diskEncryptionSets/des-hub-firewalls"
      identity = { principal_id = "00000000-0000-0000-0000-000000000303" }
    }
  }
  mock_resource "azurerm_route_table" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000100/resourceGroups/rg-hub-network/providers/Microsoft.Network/routeTables/rt-hub-gateway" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
  bootstrap        = "test-only"
  # A throwaway key generated for the tests. Its private half was never kept.
  admin_ssh_public_key = "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDQj5yx4jsHHzhkqYaW77b8i4cL5gHd4Ro1ywsVGoYT9UWA+99oIlvbfuC8iQVSljLFjsKAjV8wrV839fGCAiKhA67fVUv5Qvmwm0tREAjQIl5szXHzbJLk25U7eBTEYbk89hRujQI+im80dBw0flmSgO5GFWpQQqzZbi+iXWYnuAeQiVwnb1WpkkN3elTfmCVxRvCSaYVK/YhwvJBx1GzgKpE4xD51CitGjsZzvojcldS5J5evlOC96pmI7wBFW5GIPjPS8d9cLn49ZvLFBBeU9Ciou52c7MkQetOpZ4TQMLscegZJk6HHgfb5t+cZpes1n7+NHfyg2BnQto9NYSYbpsBSEI1zETsRROZT6kceJpKQpqaFQiw8+pwugy48V9BeYcR3GylqibfDui5u/uxtKMNcHSawSXkMgBCjlgv5Y0QAGwYoEAg0crn/LTcKBeFBA1e0FjqNoRb8s7BHr6vE2l18H5uBYjSnMEpyM5Zqoni4j6/sVEndYzUxS0SuPq8= kestrel-test-only"
}

run "every_spoke_is_peered_from_the_hub_only_for_forwarding" {
  command = plan

  assert {
    condition     = length(azurerm_virtual_network_peering.to_spoke) == 11
    error_message = "The hub peers with all ten spokes and the recovery key network."
  }
  assert {
    condition     = alltrue([for p in values(azurerm_virtual_network_peering.to_spoke) : p.allow_forwarded_traffic && !p.allow_gateway_transit && !p.use_remote_gateways])
    error_message = "Hub peerings forward traffic but never offer the gateway, so spokes reach the circuits only through the firewalls."
  }
}

run "circuit_traffic_reaches_spokes_only_through_the_firewalls" {
  command = plan

  assert {
    condition     = length(azurerm_route_table.gateway.route) == length(var.spokes)
    error_message = "The gateway subnet needs a route for every spoke."
  }
  assert {
    condition     = alltrue([for r in azurerm_route_table.gateway.route : r.next_hop_type == "VirtualAppliance" && r.next_hop_in_ip_address == var.firewall_ip])
    error_message = "Every spoke route from the gateway must go to the firewalls."
  }
}

run "the_firewall_pair_spans_zones_behind_ha_ports" {
  command = plan

  assert {
    condition     = toset([for v in values(azurerm_linux_virtual_machine.firewall) : v.zone]) == toset(["1", "2"])
    error_message = "The two firewalls sit in different availability zones."
  }
  assert {
    condition     = azurerm_lb_rule.ha_ports.protocol == "All" && azurerm_lb_rule.ha_ports.frontend_port == 0 && azurerm_lb_rule.ha_ports.backend_port == 0
    error_message = "The load balancer forwards every protocol and port, HA ports, to the pair."
  }
  assert {
    condition     = azurerm_lb.firewalls.frontend_ip_configuration[0].private_ip_address == var.firewall_ip
    error_message = "The load balancer's address is the spokes' next hop."
  }
  assert {
    condition     = alltrue([for k, n in azurerm_network_interface.firewall : n.ip_forwarding_enabled == !endswith(k, "-management")])
    error_message = "Only the untrust and trust interfaces forward traffic, never management."
  }
  assert {
    condition     = alltrue([for v in values(azurerm_linux_virtual_machine.firewall) : v.disable_password_authentication && v.encryption_at_host_enabled])
    error_message = "Firewalls allow no password sign-in, and encrypt at the host."
  }
}

run "each_firewall_runs_on_a_dedicated_host_in_its_zone" {
  command = plan

  assert {
    condition     = alltrue([for vm in values(azurerm_linux_virtual_machine.firewall) : can(regex("/providers/Microsoft.Compute/hostGroups/", vm.dedicated_host_group_id))])
    error_message = "IL5 requires Azure Dedicated Host for virtual machines in the US Gov regions."
  }
  assert {
    condition     = alltrue([for g in values(module.hosts.group_ids) : g != ""]) && length(module.hosts.group_ids) == length(azurerm_linux_virtual_machine.firewall)
    error_message = "Each firewall has its own zonal host group."
  }
}

run "firewall_disks_use_the_hub_disk_key" {
  command = plan

  assert {
    condition     = alltrue([for vm in values(azurerm_linux_virtual_machine.firewall) : vm.os_disk[0].disk_encryption_set_id == azurerm_disk_encryption_set.firewalls.id])
    error_message = "Each firewall's disk is encrypted through the hub's disk encryption set."
  }
  assert {
    condition     = azurerm_disk_encryption_set.firewalls.auto_key_rotation_enabled && endswith(azurerm_disk_encryption_set.firewalls.key_vault_key_id, "/keys/fw-disks")
    error_message = "The disk encryption set uses the hub's imported disk key and follows its rotation."
  }
}

run "the_hub_logs_every_flow" {
  command = plan

  assert {
    condition     = azurerm_network_watcher_flow_log.hub.enabled && azurerm_network_watcher_flow_log.hub.traffic_analytics[0].enabled
    error_message = "The hub's VNet flow log is on, with traffic analytics to the security workspace."
  }
}

run "only_the_platform_team_is_eligible_on_the_hub" {
  command = plan

  assert {
    condition     = keys(azurerm_pim_eligible_role_assignment.hub) == ["KESTREL Platform Cloud Administrators|azure/Contributor"]
    error_message = "Only the Platform Team's cloud administrators are eligible on the hub, for Contributor."
  }
}

run "defender_watches_the_vaults_and_exports_its_alerts" {
  command = plan

  assert {
    condition     = azurerm_security_center_subscription_pricing.resource_manager.resource_type == "Arm" && azurerm_security_center_subscription_pricing.resource_manager.tier == "Standard"
    error_message = "Defender for Resource Manager is on for the hub subscription (DE-1.1.1)."
  }
  assert {
    condition     = azurerm_security_center_subscription_pricing.key_vaults.resource_type == "KeyVaults" && azurerm_security_center_subscription_pricing.key_vaults.tier == "Standard"
    error_message = "Defender for Key Vault is on for the subscription (DA-3.12.2)."
  }
  assert {
    condition     = azurerm_security_center_automation.export.action[0].resource_id == var.log_analytics_workspace_id && azurerm_security_center_automation.export.source[0].event_source == "Alerts"
    error_message = "Defender's alerts are exported to the security workspace, where Splunk queries them."
  }
  assert {
    condition     = azurerm_security_center_subscription_pricing.cspm.resource_type == "CloudPosture" && azurerm_security_center_subscription_pricing.cspm.tier == "Standard" && toset([for e in azurerm_security_center_subscription_pricing.cspm.extension : e.name]) == toset(["AgentlessVmScanning", "SensitiveDataDiscovery"])
    error_message = "Defender CSPM is on, with agentless machine scanning and sensitive data discovery, which find exposed secrets with no agent (ID-3.5.1 and ID-3.5.2)."
  }
  assert {
    condition     = contains([for s in azurerm_security_center_automation.export.source : s.event_source], "Assessments")
    error_message = "Defender's recommendations, among them each machine's secrets findings, are exported to the security workspace (ID-3.5.1)."
  }
}

run "the_security_contact_is_a_monitored_role_address" {
  command = plan

  assert {
    condition     = azurerm_security_center_contact.security_team.name == "default" && azurerm_security_center_contact.security_team.alert_notifications && !azurerm_security_center_contact.security_team.alerts_to_admins
    error_message = "Defender for Cloud mails its alerts to the security contact, not to the subscription's owners (RS-1.4.1)."
  }
  assert {
    condition     = azurerm_security_center_contact.security_team.email == join(";", var.security_contact.emails) && length(var.security_contact.emails) >= 2
    error_message = "The contact names the Security Team's monitored address and the CSSP's operations center (RS-1.4.1)."
  }
}
