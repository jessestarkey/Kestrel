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

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
