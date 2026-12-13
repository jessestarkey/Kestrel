# Builds one spoke in its own subscription. The pipeline runs it once per spoke:
#   tofu plan -var-file=../spokes/common.tfvars -var-file=../spokes/mt1-prod.tfvars

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

module "spoke" {
  source                     = "../modules/spoke"
  name                       = var.name
  location                   = var.location
  address_space              = var.address_space
  subnets                    = var.subnets
  delegations                = var.delegations
  dns_servers                = var.dns_servers
  hub_vnet_id                = var.hub_vnet_id
  hub_firewall_ip            = var.hub_firewall_ip
  log_analytics_workspace_id = var.log_analytics_workspace_id
  flow_log                   = var.flow_log
  inbound_rules              = yamldecode(file("${path.module}/../../network/nsg-rules.yaml"))[var.name]
  tags                       = var.tags
}

module "key_vault" {
  source                      = "../modules/key-vault"
  spoke_name                  = var.name
  private_ip_address          = trimsuffix(local.vault_addresses["kv-kestrel-${var.name}"], "/32")
  location                    = var.location
  tenant_id                   = var.tenant_id
  private_endpoint_subnet_id  = module.spoke.subnet_ids["private-endpoints"]
  vault_private_dns_zone_id   = var.vault_private_dns_zone_id
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tier0_admin_group_object_id = var.tier0_admin_group_object_id
  generated_keys              = var.generated_keys
  workload_grants             = merge(var.workload_grants, local.register_grants)
  tags                        = var.tags
}

# The spoke's recovery vault in the second IL5 region. It holds the same imported keys
# as the spoke's own vault, so a recovery never waits on one (KMP, Section 2). Its
# private endpoint sits in the recovery key network. It gets no workload grants until a
# recovery rebuilds the spoke's workloads. DA-3.5.1.
module "recovery_vault" {
  source                      = "../modules/key-vault"
  spoke_name                  = "${var.name}-dr"
  vault_name                  = "kv-kdr-${var.name}"
  private_ip_address          = trimsuffix(local.vault_addresses["kv-kdr-${var.name}"], "/32")
  location                    = "usgovarizona"
  tenant_id                   = var.tenant_id
  private_endpoint_subnet_id  = var.recovery_private_endpoint_subnet_id
  vault_private_dns_zone_id   = var.vault_private_dns_zone_id
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tier0_admin_group_object_id = var.tier0_admin_group_object_id
  tags                        = var.tags
}

module "hosts" {
  source   = "../modules/dedicated-hosts"
  count    = length(var.host_groups) > 0 ? 1 : 0
  name     = var.name
  location = var.location
  groups   = var.host_groups
  hosts    = var.hosts
  tags     = var.tags
}

# Each cluster runs on the spoke's regional host group, named nodes.
# This spoke's AKS workload identities, from the register. ID-3.1.1.
locals {
  register = yamldecode(file("${path.module}/../../identity/workloads.yaml")).identities
  # Each vault's fixed endpoint address, from the rule base. DA-3.11.1.
  vault_addresses = yamldecode(file("${path.module}/../../network/rulebase.yaml")).addresses
  workloads       = [for w in local.register : w if w.spoke == var.name && w.mechanism == "aks-workload-identity"]

  # Each registered identity's grants on this spoke's vault, and its roles on this
  # spoke's subscription, wherever the identity itself lives. DA-3.10 and AP-2.22.
  register_grants = merge([for w in local.register : {
    for g in w.vault_grants : "${w.name}-${g.name}" => {
      principal_id = var.workload_principal_ids[w.name]
      object_kind  = g.kind
      object_name  = g.name
      role         = g.role
    } if g.spoke == var.name
  }]...)
  register_roles = merge([for w in local.register : {
    for r in w.azure_roles : "${w.name}-${r.role}" => {
      principal_id = var.workload_principal_ids[w.name]
      role         = r.role
    } if r.spoke == var.name
  }]...)
}

resource "azurerm_role_assignment" "workload" {
  for_each             = local.register_roles
  scope                = "/subscriptions/${var.subscription_id}"
  role_definition_name = each.value.role
  principal_id         = each.value.principal_id
  principal_type       = "ServicePrincipal"
  description          = "From infra/identity/workloads.yaml"
}

output "workload_client_ids" {
  description = "Each workload identity's client ID, by cluster."
  value       = { for k, m in module.aks : k => m.workload_client_ids }
}

output "workload_principal_ids" {
  description = "Each workload identity's principal ID, which the pipeline writes into spokes/common.tfvars."
  value       = merge([for m in module.aks : m.workload_principal_ids]...)
}

module "aks" {
  source                     = "../modules/aks"
  for_each                   = var.clusters
  name                       = each.key == "prod" ? var.name : "${var.name}-${each.key}"
  location                   = var.location
  kubernetes_version         = var.kubernetes_version
  subnet_id                  = module.spoke.subnet_ids["aks"]
  host_group_id              = module.hosts[0].group_ids["nodes"]
  private_dns_zone_id        = var.aks_private_dns_zone_id
  tenant_id                  = var.tenant_id
  admin_group_object_ids     = [var.cluster_admin_group_object_id]
  key_vault_id               = module.key_vault.vault_id
  key_vault_uri              = module.key_vault.vault_uri
  etcd_key_version           = each.value.etcd_key_version
  system_pool                = each.value.system_pool
  user_pools                 = each.value.user_pools
  maintenance_day            = each.value.maintenance_day
  log_analytics_workspace_id = var.log_analytics_workspace_id
  mesh_revision              = var.mesh_revision
  mesh_ca                    = var.mesh_ca
  workload_identities        = { for w in local.workloads : w.name => { namespace = w.namespace, service_account = w.service_account, owner = w.owner } if w.cluster == each.key }
  tags                       = var.tags
}

output "vnet_id" {
  value = module.spoke.vnet_id
}

output "vault_uri" {
  value = module.key_vault.vault_uri
}
