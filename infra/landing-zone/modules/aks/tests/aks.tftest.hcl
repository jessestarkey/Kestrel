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
  mock_resource "azurerm_monitor_data_collection_rule" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-aks/providers/Microsoft.Insights/dataCollectionRules/dcr-kestrel-ci-mt1-prod"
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
  mesh_revision              = "asm-1-30"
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

run "the_mesh_runs_with_an_internal_gateway_only" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.service_mesh_profile[0].mode == "Istio" && azurerm_kubernetes_cluster.this.service_mesh_profile[0].revisions == tolist(["asm-1-30"])
    error_message = "Every cluster runs the Istio add-on at the program's revision."
  }
  assert {
    condition     = azurerm_kubernetes_cluster.this.service_mesh_profile[0].internal_ingress_gateway_enabled && !azurerm_kubernetes_cluster.this.service_mesh_profile[0].external_ingress_gateway_enabled
    error_message = "The mesh has an internal ingress gateway only. Users arrive through the edge."
  }
  assert {
    condition     = length(azurerm_kubernetes_cluster.this.service_mesh_profile[0].certificate_authority) == 0 && length(azurerm_role_assignment.mesh_ca) == 0
    error_message = "A spoke whose vault holds no mesh CA configures none and grants nothing."
  }
}

run "the_mesh_ca_comes_from_the_vault_one_secret_at_a_time" {
  command = plan
  variables {
    mesh_ca = { root = "mesh-root-cert", chain = "mesh-cert-chain", cert = "mesh-ca-cert", key = "mesh-ca-key" }
  }
  override_resource {
    target = azurerm_kubernetes_cluster.this
    values = {
      id              = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-mt1-prod-aks/providers/Microsoft.ContainerService/managedClusters/aks-mt1-prod"
      oidc_issuer_url = "https://usgovvirginia.oic.prod-aks.azure.us/00000000-0000-0000-0000-000000000000/00000000-0000-0000-0000-000000000001/"
      key_vault_secrets_provider = {
        secret_identity = [{ client_id = "00000000-0000-0000-0000-000000000304", object_id = "00000000-0000-0000-0000-000000000303", user_assigned_identity_id = "" }]
      }
    }
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.service_mesh_profile[0].certificate_authority[0].key_vault_id == var.key_vault_id && azurerm_kubernetes_cluster.this.service_mesh_profile[0].certificate_authority[0].key_object_name == "mesh-ca-key"
    error_message = "istiod's plug-in CA comes from the spoke's own vault."
  }
  assert {
    condition     = length(azurerm_role_assignment.mesh_ca) == 4 && alltrue([for r in azurerm_role_assignment.mesh_ca : r.role_definition_name == "Key Vault Secrets User" && strcontains(r.scope, "/secrets/")])
    error_message = "The CSI driver reads each of the four CA secrets, and nothing else in the vault."
  }
}

run "a_revision_outside_the_add_on_is_refused" {
  command = plan
  variables {
    mesh_revision = "1.30.1"
  }
  expect_failures = [var.mesh_revision]
}

run "a_revision_that_needs_privileged_init_containers_is_refused" {
  command = plan
  variables {
    mesh_revision = "asm-1-27"
  }
  expect_failures = [var.mesh_revision]
}

run "container_insights_reports_to_the_security_workspace" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.oms_agent[0].log_analytics_workspace_id == var.log_analytics_workspace_id && azurerm_kubernetes_cluster.this.oms_agent[0].msi_auth_for_monitoring_enabled
    error_message = "Container Insights sends the cluster's container logs to the security workspace, signed in with the cluster's managed identity, so kube-bench and Gatekeeper audit results reach Splunk."
  }
}

run "runtime_events_and_inventories_reach_the_security_workspace" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.this.microsoft_defender[0].log_analytics_workspace_id == var.log_analytics_workspace_id
    error_message = "The Defender for Containers sensor runs on every node and reports to the security workspace."
  }
  assert {
    condition = alltrue([for s in ["Microsoft-ContainerLogV2", "Microsoft-KubeEvents", "Microsoft-KubePodInventory", "Microsoft-ContainerInventory"] :
    contains(azurerm_monitor_data_collection_rule.container_insights.data_sources[0].extension[0].streams, s)])
    error_message = "Container Insights collects container output, Kubernetes events, and the inventories that name each container."
  }
  assert {
    condition     = azurerm_monitor_data_collection_rule.container_insights.destinations[0].log_analytics[0].workspace_resource_id == var.log_analytics_workspace_id
    error_message = "Container Insights writes to the security workspace."
  }
}

run "a_cluster_without_kubernetes_events_is_refused" {
  command = plan

  variables {
    container_insights_streams = ["Microsoft-ContainerLogV2", "Microsoft-KubePodInventory", "Microsoft-ContainerInventory"]
  }

  expect_failures = [var.container_insights_streams]
}
