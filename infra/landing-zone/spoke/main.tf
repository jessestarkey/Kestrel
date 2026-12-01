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

output "vnet_id" {
  value = module.spoke.vnet_id
}

output "vault_uri" {
  value = module.key_vault.vault_uri
}
