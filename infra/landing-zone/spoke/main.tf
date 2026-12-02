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
  tags                       = var.tags
}

module "key_vault" {
  source                      = "../modules/key-vault"
  spoke_name                  = var.name
  location                    = var.location
  tenant_id                   = var.tenant_id
  private_endpoint_subnet_id  = module.spoke.subnet_ids["private-endpoints"]
  vault_private_dns_zone_id   = var.vault_private_dns_zone_id
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tier0_admin_group_object_id = var.tier0_admin_group_object_id
  generated_keys              = var.generated_keys
  workload_grants             = var.workload_grants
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
  workloads = [for w in yamldecode(file("${path.module}/../../identity/workloads.yaml")).identities : w if w.spoke == var.name && w.mechanism == "aks-workload-identity"]
}

output "workload_client_ids" {
  description = "Each workload identity's client ID, by cluster."
  value       = { for k, m in module.aks : k => m.workload_client_ids }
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
  workload_identities        = { for w in local.workloads : w.name => { namespace = w.namespace, service_account = w.service_account, owner = w.owner } if w.cluster == each.key }
  tags                       = var.tags
}

output "vnet_id" {
  value = module.spoke.vnet_id
}

output "vault_uri" {
  value = module.key_vault.vault_uri
}
