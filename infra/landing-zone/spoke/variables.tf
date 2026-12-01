variable "subscription_id" {
  description = "The spoke's own subscription."
  type        = string
}

variable "name" {
  type = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "address_space" {
  type = string
}

variable "subnets" {
  type = map(string)
}

variable "delegations" {
  type    = map(string)
  default = {}
}

variable "dns_servers" {
  type = list(string)
}

variable "hub_vnet_id" {
  type = string
}

variable "hub_firewall_ip" {
  type = string
}

variable "log_analytics_workspace_id" {
  type = string
}

variable "tags" {
  type = map(string)
}

variable "tenant_id" {
  type = string
}

variable "vault_private_dns_zone_id" {
  type = string
}

variable "tier0_admin_group_object_id" {
  type = string
}

variable "generated_keys" {
  type    = any
  default = {}
}

variable "workload_grants" {
  type    = any
  default = {}
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
