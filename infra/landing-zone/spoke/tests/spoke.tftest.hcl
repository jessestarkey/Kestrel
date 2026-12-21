# Tests one spoke's values against the spoke root, with a mock provider so they need
# no tenant. Run from infra/landing-zone/spoke once per spoke:
#   tofu test -var-file=../spokes/common.tfvars -var-file=../spokes/mt1-prod.tfvars

mock_provider "azurerm" {
  mock_resource "azurerm_subnet" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-network/providers/Microsoft.Network/virtualNetworks/vnet-spoke/subnets/aks" }
  }
  mock_resource "azurerm_virtual_network" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-network/providers/Microsoft.Network/virtualNetworks/vnet-spoke" }
  }
  mock_resource "azurerm_network_security_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-network/providers/Microsoft.Network/networkSecurityGroups/nsg-spoke" }
  }
  mock_resource "azurerm_route_table" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-network/providers/Microsoft.Network/routeTables/rt-spoke" }
  }
  mock_resource "azurerm_key_vault" {
    defaults = {
      id        = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-spoke"
      vault_uri = "https://kv-kestrel-spoke.vault.usgovcloudapi.net/"
    }
  }
  mock_resource "azurerm_role_definition" {
    defaults = { role_definition_resource_id = "/subscriptions/00000000-0000-0000-0000-000000000008/providers/Microsoft.Authorization/roleDefinitions/11111111-1111-1111-1111-111111111111" }
  }
  mock_resource "azurerm_dedicated_host_group" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-hosts/providers/Microsoft.Compute/hostGroups/hg-spoke-nodes" }
  }
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-aks/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-spoke-aks"
      principal_id = "00000000-0000-0000-0000-000000000301"
    }
  }
  mock_resource "azurerm_disk_encryption_set" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-aks/providers/Microsoft.Compute/diskEncryptionSets/des-spoke-aks"
      identity = { principal_id = "00000000-0000-0000-0000-000000000302" }
    }
  }
  mock_resource "azurerm_monitor_data_collection_rule" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-aks/providers/Microsoft.Insights/dataCollectionRules/dcr-kestrel-ci-spoke" }
  }
  mock_resource "azurerm_kubernetes_cluster" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-spoke-aks/providers/Microsoft.ContainerService/managedClusters/aks-spoke"
      key_vault_secrets_provider = {
        secret_identity = [{ client_id = "00000000-0000-0000-0000-000000000304", object_id = "00000000-0000-0000-0000-000000000303", user_assigned_identity_id = "" }]
      }
    }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_spoke_plans_with_its_values" {
  command = plan

  assert {
    condition     = length(var.clusters) == 0 || length(var.host_groups) > 0
    error_message = "A spoke with clusters needs dedicated hosts for their nodes."
  }
  assert {
    condition     = length(var.clusters) == 0 || var.cluster_admin_group_object_id != null
    error_message = "A spoke with clusters names its team's cluster administration group."
  }
  assert {
    condition     = length(var.clusters) == 0 || contains(keys(var.subnets), "aks")
    error_message = "A spoke with clusters needs an aks subnet."
  }
  assert {
    condition     = length(module.spoke.flow_log_ids) == 1
    error_message = "Every spoke logs its VNet's flows."
  }
  assert {
    condition     = alltrue([for w in local.workloads : contains(keys(var.clusters), w.cluster)])
    error_message = "Every workload identity registered for this spoke names one of its clusters."
  }
}

run "only_the_owning_team_is_eligible_on_the_spoke" {
  command = plan

  assert {
    condition     = alltrue([for k, v in azurerm_pim_eligible_role_assignment.spoke : endswith(k, "|azure/Contributor") && v.scope == "/subscriptions/${var.subscription_id}"])
    error_message = "A spoke's only eligible role is its owning team's Contributor, on its own subscription."
  }
  assert {
    condition     = length(azurerm_pim_eligible_role_assignment.spoke) == 1
    error_message = "Exactly one group, the owning team's cloud administrators, is eligible on each spoke."
  }
}

run "the_nsg_admits_the_cluster_and_load_balancer_before_denying_the_rest" {
  command = plan

  assert {
    condition     = anytrue([for r in module.spoke.nsg_rules : r.name == "azure-load-balancer-any" && r.source_address_prefix == "AzureLoadBalancer"])
    error_message = "Azure Load Balancer probes are allowed above the deny-all rule, as Microsoft requires."
  }
  assert {
    condition     = !contains(keys(var.subnets), "aks") || anytrue([for r in module.spoke.nsg_rules : r.name == "aks-node-to-node-any"])
    error_message = "A spoke with a cluster allows node-to-node traffic within its AKS subnet."
  }
  assert {
    condition     = alltrue([for r in module.spoke.nsg_rules : r.access == "Deny" ? (r.priority == 4096 || startswith(r.name, "vault-")) : r.priority < 4096])
    error_message = "Only the last rule and each vault's rule deny, and every allow sits above the last."
  }
  assert {
    condition = alltrue([
      for v in module.spoke.nsg_rules : alltrue([for r in module.spoke.nsg_rules : r.priority > v.priority if !startswith(r.name, "vault-")]) if startswith(v.name, "vault-")
    ])
    error_message = "Every vault's rules come before any other rule that could admit its address (DA-3.11.1)."
  }
}

run "defender_watches_the_vaults_and_exports_its_alerts" {
  command = plan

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
  assert {
    condition     = azurerm_security_center_subscription_pricing.containers.resource_type == "Containers" && azurerm_security_center_subscription_pricing.containers.tier == "Standard"
    error_message = "Defender for Containers is on, so its sensor's runtime detections on each cluster are raised and exported (DE-2.3.2)."
  }
}

# DE-1.1.1, under infra/detection/native.yaml.
run "defender_watches_the_control_plane_and_holds_ai_protection_back" {
  command = plan

  assert {
    condition     = azurerm_security_center_subscription_pricing.resource_manager.resource_type == "Arm" && azurerm_security_center_subscription_pricing.resource_manager.tier == "Standard"
    error_message = "Defender for Resource Manager is on for the subscription (DE-1.1.1)."
  }
  assert {
    condition     = length(azurerm_security_center_subscription_pricing.ai_services) == 0
    error_message = "Defender for AI Services stays off until the abuse monitoring approval is confirmed to hold with it (DE-1.1.1)."
  }
}

run "ai_protection_turns_on_when_confirmed" {
  command = plan

  variables {
    ai_threat_protection = true
  }

  assert {
    condition     = azurerm_security_center_subscription_pricing.ai_services[0].resource_type == "AI" && azurerm_security_center_subscription_pricing.ai_services[0].tier == "Standard"
    error_message = "Setting ai_threat_protection turns Defender for AI Services on (DE-1.1.1)."
  }
}
run "defender_watches_every_data_service" {
  command = plan

  assert {
    condition     = toset(keys(azurerm_security_center_subscription_pricing.data_services)) == toset(["StorageAccounts", "SqlServers", "OpenSourceRelationalDatabases"]) && alltrue([for p in azurerm_security_center_subscription_pricing.data_services : p.tier == "Standard"])
    error_message = "Defender for Storage, SQL, and open-source relational databases are on for the subscription (DA-1.4.1)."
  }

  assert {
    condition     = azurerm_security_center_subscription_pricing.data_services["StorageAccounts"].subplan == "DefenderForStorageV2" && [for e in azurerm_security_center_subscription_pricing.data_services["StorageAccounts"].extension : e.name] == ["OnUploadMalwareScanning"]
    error_message = "Defender for Storage runs per storage account with on-upload malware scanning, and without the sensitive data extension Azure Government lacks (DI-5.2.6)."
  }

  assert {
    condition     = one(azurerm_security_center_subscription_pricing.data_services["StorageAccounts"].extension).additional_extension_properties["BlobScanResultsOptions"] == "BlobIndexTags" && tonumber(one(azurerm_security_center_subscription_pricing.data_services["StorageAccounts"].extension).additional_extension_properties["CapGBPerMonthPerStorageAccount"]) > 0
    error_message = "Each scanned blob is tagged with its result, under a monthly cap (DI-5.2.6)."
  }
}

run "defender_watches_every_cluster" {
  command = plan

  assert {
    condition     = azurerm_security_center_subscription_pricing.containers.resource_type == "Containers" && azurerm_security_center_subscription_pricing.containers.tier == "Standard" && contains([for e in azurerm_security_center_subscription_pricing.containers.extension : e.name], "ContainerSensor")
    error_message = "Defender for Containers is on for the subscription, with its runtime sensor (DI-5.2.5)."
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
