# Tests for the AKS baseline module, against a mock provider so they need no tenant.
# Run from this directory: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_user_assigned_identity" {
    defaults = {
      id           = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-aks/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-mt1-prod-aks"
      principal_id = "00000000-0000-0000-0000-000000000301"
    }
  }
  mock_resource "azurerm_disk_encryption_set" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-aks/providers/Microsoft.Compute/diskEncryptionSets/des-mt1-prod-aks"
      identity = { principal_id = "00000000-0000-0000-0000-000000000302" }
    }
  }
  mock_resource "azurerm_kubernetes_cluster" {
    defaults = {
      id              = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-aks/providers/Microsoft.ContainerService/managedClusters/aks-mt1-prod"
      oidc_issuer_url = "https://usgovvirginia.oic.prod-aks.azure.us/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000001/"
    }
  }
}

# Mission Team 1 Prod's cluster, from spokes/mt1-prod.tfvars and spokes/common.tfvars.
variables {
  name                       = "mt1-prod"
  location                   = "usgovvirginia"
  kubernetes_version         = "1.32"
  subnet_id                  = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-network/providers/Microsoft.Network/virtualNetworks/vnet-mt1-prod/subnets/aks"
  host_group_id              = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-hosts/providers/Microsoft.Compute/hostGroups/hg-mt1-prod-nodes"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-dns/providers/Microsoft.Network/privateDnsZones/privatelink.usgovvirginia.azmk8s.io"
  tenant_id                  = "00000000-0000-0000-0000-000000000000"
  admin_group_object_ids     = ["00000000-0000-0000-0000-000000000110"]
  key_vault_id               = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-keys/providers/Microsoft.KeyVault/vaults/kv-kestrel-mt1-prod"
  key_vault_uri              = "https://kv-kestrel-mt1-prod.vault.usgovcloudapi.net/"
  etcd_key_version           = "0123456789abcdef0123456789abcdef"
  system_pool                = { vm_size = "Standard_D4s_v5", node_count = 2 }
  user_pools                 = { apps = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 } }
  log_analytics_workspace_id = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
  tags                       = { owner-team = "Mission Team 1" }
}

run "every_node_pool_runs_on_the_dedicated_hosts" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.default_node_pool[0].host_group_id == var.host_group_id
    error_message = "The system pool must run on the spoke's dedicated host group."
  }
  assert {
    condition     = alltrue([for p in values(azurerm_kubernetes_cluster_node_pool.user) : p.host_group_id == var.host_group_id])
    error_message = "Every user pool must run on the spoke's dedicated host group."
  }
}

run "nodes_are_fips_encrypted_and_private" {
  command = plan

  assert {
    condition = alltrue(concat(
      [azurerm_kubernetes_cluster.this.default_node_pool[0].fips_enabled, azurerm_kubernetes_cluster.this.default_node_pool[0].host_encryption_enabled, !azurerm_kubernetes_cluster.this.default_node_pool[0].node_public_ip_enabled],
      flatten([for p in values(azurerm_kubernetes_cluster_node_pool.user) : [p.fips_enabled, p.host_encryption_enabled, !p.node_public_ip_enabled]])
    ))
    error_message = "Every node pool uses FIPS images, encrypts at the host, and has no public address."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_kubernetes_cluster_node_pool.user : p.node_labels["kestrel.mil/pool"] == k])
    error_message = "Each user pool carries its name as a label, which workloads such as the pipeline's job pods select."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.default_node_pool[0].only_critical_addons_enabled
    error_message = "The system pool runs only critical add-ons, so workloads land on user pools."
  }
}

run "access_is_private_and_through_entra_only" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.private_cluster_enabled && !azurerm_kubernetes_cluster.this.private_cluster_public_fqdn_enabled
    error_message = "The API server is private, with no public name."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.local_account_disabled && !azurerm_kubernetes_cluster.this.run_command_enabled
    error_message = "Local accounts and run command are off, so Entra ID and Azure RBAC are the only way in."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.azure_active_directory_role_based_access_control[0].azure_rbac_enabled
    error_message = "Cluster permissions come from Azure RBAC."
  }
}

run "secrets_and_disks_use_customer_managed_keys" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.key_management_service[0].key_vault_network_access == "Private"
    error_message = "etcd encryption reaches the vault privately."
  }
  assert {
    condition     = endswith(azurerm_kubernetes_cluster.this.key_management_service[0].key_vault_key_id, "/keys/aks-etcd/${var.etcd_key_version}")
    error_message = "etcd uses the spoke's imported etcd key at its current version."
  }
  assert {
    condition     = azurerm_disk_encryption_set.nodes.auto_key_rotation_enabled
    error_message = "Node disk encryption follows the disk key's rotation."
  }
  assert {
    condition     = azurerm_role_assignment.etcd_key.scope == "${var.key_vault_id}/keys/aks-etcd" && azurerm_role_assignment.disk_key.scope == "${var.key_vault_id}/keys/aks-disks"
    error_message = "Each identity is granted its one key, not the vault."
  }
}

run "pods_are_policed_and_egress_goes_to_the_hub" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.network_profile[0].network_policy == "cilium" && azurerm_kubernetes_cluster.this.network_profile[0].outbound_type == "userDefinedRouting"
    error_message = "Cilium enforces network policy, and egress follows the spoke's route to the hub firewalls."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.azure_policy_enabled
    error_message = "The Azure Policy add-on enforces the pod baseline at admission."
  }
}

run "a_cluster_off_the_dedicated_hosts_is_refused" {
  command = plan

  variables {
    host_group_id = ""
  }

  expect_failures = [var.host_group_id]
}

run "a_single_node_system_pool_is_refused" {
  command = plan

  variables {
    system_pool = { vm_size = "Standard_D4s_v5", node_count = 1 }
  }

  expect_failures = [var.system_pool]
}

run "workloads_get_federated_identities_and_no_secret" {
  command = plan
  variables {
    workload_identities = {
      analyst-api = { namespace = "analyst", service_account = "analyst-api", owner = "Mission Team 1" }
    }
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.oidc_issuer_enabled && azurerm_kubernetes_cluster.this.workload_identity_enabled
    error_message = "Every cluster issues OIDC tokens and runs the workload identity webhook."
  }
  assert {
    condition     = azurerm_federated_identity_credential.workload["analyst-api"].subject == "system:serviceaccount:analyst:analyst-api" && tolist(azurerm_federated_identity_credential.workload["analyst-api"].audience) == tolist(["api://AzureADTokenExchange"])
    error_message = "Each identity is trusted only for its own namespace and service account."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.network_profile[0].advanced_networking[0].security_enabled
    error_message = "Advanced Container Networking security is on, for the Entra FQDN policy."
  }
}
