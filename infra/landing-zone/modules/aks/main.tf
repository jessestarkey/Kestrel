# One AKS cluster on KESTREL's shared baseline. DI-3.2.4.
#
# Every cluster, whether dev, test, stage, prod, or model serving, is built from this
# module, so none can drift from the baseline by being built differently:
#
# - Its nodes run only on the subscription's dedicated hosts, as IL5 requires in the
#   US Gov regions, on FIPS-enabled Azure Linux with encryption at the host.
# - Its API server is private, local accounts are off, and access is by Entra ID and
#   Azure RBAC only. Run command is off, so no one reaches nodes around that access.
# - Secrets in etcd and the nodes' disks are encrypted with customer-managed keys from
#   the spoke's vault, as IL5 requires for AKS. Those keys are generated in the nShield
#   HSMs and imported (KMP, Section 3).
# - Pods get Azure CNI overlay addresses with Cilium network policy, and all egress
#   follows the spoke's route table to the hub firewalls. Advanced Container
#   Networking's security features add FQDN policy, which lets workload identity pods
#   reach only Entra ID's sign-in host for their tokens.
# - Each workload that needs Azure access gets a user-assigned identity federated to
#   this cluster's OIDC issuer for one namespace's service account, and no secret.
# - The Istio add-on runs the service mesh at one revision, with an internal ingress
#   gateway only. Where the spoke's vault holds the mesh CA, istiod issues workload
#   identities under it, so they chain to the program PKI. Each workload namespace's
#   baseline sets mutual TLS to STRICT. DA-2.2.
# - The Azure Policy add-on enforces the baseline's pod rules at admission, and the
#   cluster takes patch upgrades and weekly node image updates in its maintenance window.

locals {
  key_vault_url = trimsuffix(var.key_vault_uri, "/")
}

resource "azurerm_resource_group" "cluster" {
  name     = "rg-${var.name}-aks"
  location = var.location
  tags     = var.tags
}

resource "azurerm_user_assigned_identity" "cluster" {
  name                = "id-${var.name}-aks"
  location            = var.location
  resource_group_name = azurerm_resource_group.cluster.name
  tags                = var.tags
}

# The cluster identity creates nodes on the host group and registers its private zone.
resource "azurerm_role_assignment" "host_group" {
  scope                = var.host_group_id
  role_definition_name = "Contributor"
  principal_id         = azurerm_user_assigned_identity.cluster.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_role_assignment" "private_dns" {
  scope                = var.private_dns_zone_id
  role_definition_name = "Private DNS Zone Contributor"
  principal_id         = azurerm_user_assigned_identity.cluster.principal_id
  principal_type       = "ServicePrincipal"
}

# etcd encryption uses one key, and the cluster identity may use only that key.
resource "azurerm_role_assignment" "etcd_key" {
  scope                = "${var.key_vault_id}/keys/${var.etcd_key_name}"
  role_definition_name = "Key Vault Crypto User"
  principal_id         = azurerm_user_assigned_identity.cluster.principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_disk_encryption_set" "nodes" {
  name                      = "des-${var.name}-aks"
  location                  = var.location
  resource_group_name       = azurerm_resource_group.cluster.name
  key_vault_key_id          = "${local.key_vault_url}/keys/${var.disk_key_name}"
  auto_key_rotation_enabled = true
  tags                      = var.tags

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_role_assignment" "disk_key" {
  scope                = "${var.key_vault_id}/keys/${var.disk_key_name}"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_disk_encryption_set.nodes.identity[0].principal_id
  principal_type       = "ServicePrincipal"
}

resource "azurerm_kubernetes_cluster" "this" {
  name                = "aks-${var.name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.cluster.name
  dns_prefix          = "aks-${var.name}"
  kubernetes_version  = var.kubernetes_version
  sku_tier            = "Standard"
  tags                = var.tags

  private_cluster_enabled             = true
  private_cluster_public_fqdn_enabled = false
  private_dns_zone_id                 = var.private_dns_zone_id
  local_account_disabled              = true
  role_based_access_control_enabled   = true
  run_command_enabled                 = false
  oidc_issuer_enabled                 = true
  workload_identity_enabled           = true
  azure_policy_enabled                = true
  image_cleaner_enabled               = true
  image_cleaner_interval_hours        = 48
  disk_encryption_set_id              = azurerm_disk_encryption_set.nodes.id
  automatic_upgrade_channel           = "patch"
  node_os_upgrade_channel             = "NodeImage"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.cluster.id]
  }

  azure_active_directory_role_based_access_control {
    tenant_id              = var.tenant_id
    azure_rbac_enabled     = true
    admin_group_object_ids = var.admin_group_object_ids
  }

  key_management_service {
    key_vault_key_id         = "${local.key_vault_url}/keys/${var.etcd_key_name}/${var.etcd_key_version}"
    key_vault_network_access = "Private"
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    network_data_plane  = "cilium"
    network_policy      = "cilium"
    outbound_type       = "userDefinedRouting"
    load_balancer_sku   = "standard"

    advanced_networking {
      security_enabled      = true
      observability_enabled = false
    }
  }

  default_node_pool {
    name                         = "system"
    vm_size                      = var.system_pool.vm_size
    node_count                   = var.system_pool.node_count
    only_critical_addons_enabled = true
    vnet_subnet_id               = var.subnet_id
    host_group_id                = var.host_group_id
    fips_enabled                 = true
    host_encryption_enabled      = true
    node_public_ip_enabled       = false
    os_sku                       = "AzureLinux"
    os_disk_type                 = "Managed"
    temporary_name_for_rotation  = "systemtmp"
    tags                         = var.tags

    upgrade_settings {
      max_surge = "1"
    }
  }

  service_mesh_profile {
    mode                             = "Istio"
    revisions                        = [var.mesh_revision]
    internal_ingress_gateway_enabled = true
    external_ingress_gateway_enabled = false

    dynamic "certificate_authority" {
      for_each = var.mesh_ca == null ? [] : [var.mesh_ca]
      content {
        key_vault_id           = var.key_vault_id
        root_cert_object_name  = certificate_authority.value.root
        cert_chain_object_name = certificate_authority.value.chain
        cert_object_name       = certificate_authority.value.cert
        key_object_name        = certificate_authority.value.key
      }
    }
  }

  # Container Insights, signed in with the cluster's managed identity, so kube-bench's
  # node reports and Gatekeeper's audit violations reach the security workspace, where
  # Splunk's kube_runtime query reads them. DI-4.4.1.
  oms_agent {
    log_analytics_workspace_id      = var.log_analytics_workspace_id
    msi_auth_for_monitoring_enabled = true
  }

  # The Defender for Containers sensor on every node, reporting to the security workspace.
  # It detects malicious processes, container escapes, malware in running containers, a
  # shell in a container, and a binary added after the image was built. Its alerts leave
  # through the spoke's continuous export, not Defender XDR (CCB-2027-075). DI-5.2.5 and
  # DE-2.3.2.
  microsoft_defender {
    log_analytics_workspace_id = var.log_analytics_workspace_id
  }

  # The secrets store CSI driver, which reads istiod's plug-in CA and any secret a
  # workload mounts. It reaches only the secrets it is granted one at a time.
  key_vault_secrets_provider {
    secret_rotation_enabled = true
  }

  maintenance_window_node_os {
    frequency   = "Weekly"
    interval    = 1
    day_of_week = var.maintenance_day
    start_time  = "02:00"
    utc_offset  = "+00:00"
    duration    = 4
  }

  depends_on = [
    azurerm_role_assignment.host_group,
    azurerm_role_assignment.private_dns,
    azurerm_role_assignment.etcd_key,
    azurerm_role_assignment.disk_key,
  ]
}

resource "azurerm_kubernetes_cluster_node_pool" "user" {
  for_each                = var.user_pools
  name                    = each.key
  kubernetes_cluster_id   = azurerm_kubernetes_cluster.this.id
  mode                    = "User"
  vm_size                 = each.value.vm_size
  auto_scaling_enabled    = true
  min_count               = each.value.min_count
  max_count               = each.value.max_count
  vnet_subnet_id          = var.subnet_id
  host_group_id           = var.host_group_id
  fips_enabled            = true
  host_encryption_enabled = true
  node_public_ip_enabled  = false
  os_sku                  = "AzureLinux"
  node_labels             = { "kestrel.mil/pool" = each.key }
  node_taints             = each.value.taints
  tags                    = var.tags

  upgrade_settings {
    max_surge = "1"
  }
}

# Resource-specific tables, because data export cannot send AzureDiagnostics. kube-audit
# lands in AKSAudit, and kube-apiserver and guard in AKSControlPlane, both exported.
resource "azurerm_monitor_diagnostic_setting" "cluster" {
  name                           = "to-splunk"
  target_resource_id             = azurerm_kubernetes_cluster.this.id
  log_analytics_workspace_id     = var.log_analytics_workspace_id
  log_analytics_destination_type = "Dedicated"

  enabled_log {
    category = "kube-audit"
  }
  enabled_log {
    category = "kube-apiserver"
  }
  enabled_log {
    category = "guard"
  }
}

# What Container Insights collects from each node, set here rather than left to the
# default rule, so every cluster built from this module collects the same streams.
# DE-2.3.2 and DE-2.3.4. KubeEvents carries each container's start, stop, image pull, and
# failed mount. KubePodInventory and ContainerInventory tie each container ID to its pod,
# namespace, node, and image digest at collection, since container IDs last minutes.
# ContainerLogV2 carries every container's own output, which application logs ride on.
resource "azurerm_monitor_data_collection_rule" "container_insights" {
  name                = "dcr-kestrel-ci-${var.name}"
  location            = var.location
  resource_group_name = azurerm_resource_group.cluster.name
  tags                = var.tags

  destinations {
    log_analytics {
      workspace_resource_id = var.log_analytics_workspace_id
      name                  = "security-workspace"
    }
  }

  data_flow {
    streams      = var.container_insights_streams
    destinations = ["security-workspace"]
  }

  data_sources {
    extension {
      name           = "ContainerInsightsExtension"
      extension_name = "ContainerInsights"
      streams        = var.container_insights_streams
      extension_json = jsonencode({
        dataCollectionSettings = {
          interval               = "1m"
          namespaceFilteringMode = "Off"
          enableContainerLogV2   = true
        }
      })
    }
  }
}

resource "azurerm_monitor_data_collection_rule_association" "container_insights" {
  name                    = "ContainerInsightsExtension"
  target_resource_id      = azurerm_kubernetes_cluster.this.id
  data_collection_rule_id = azurerm_monitor_data_collection_rule.container_insights.id
}

# Workload identities for this cluster's pods. ID-3.1.1 and ID-3.1.3. Each identity is
# trusted only for its own namespace and service account, and holds no role here.
resource "azurerm_user_assigned_identity" "workload" {
  for_each            = var.workload_identities
  name                = "id-${var.name}-${each.key}"
  location            = var.location
  resource_group_name = azurerm_resource_group.cluster.name
  tags                = merge(var.tags, { owner-team = each.value.owner })
}

resource "azurerm_federated_identity_credential" "workload" {
  for_each                  = var.workload_identities
  name                      = "${var.name}-${each.value.namespace}-${each.value.service_account}"
  user_assigned_identity_id = azurerm_user_assigned_identity.workload[each.key].id
  issuer                    = azurerm_kubernetes_cluster.this.oidc_issuer_url
  subject                   = "system:serviceaccount:${each.value.namespace}:${each.value.service_account}"
  audience                  = ["api://AzureADTokenExchange"]
}

# The CSI driver's identity reads only the four mesh CA objects, one secret at a time.
resource "azurerm_role_assignment" "mesh_ca" {
  for_each             = var.mesh_ca == null ? {} : var.mesh_ca
  scope                = "${var.key_vault_id}/secrets/${each.value}"
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_kubernetes_cluster.this.key_vault_secrets_provider[0].secret_identity[0].object_id
  principal_type       = "ServicePrincipal"
  description          = "The mesh's plug-in CA, KMP Section 4"
}
