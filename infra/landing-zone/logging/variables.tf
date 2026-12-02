variable "subscription_id" {
  description = "Platform Prod's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "private_endpoint_subnet_id" {
  description = "Platform Prod's private endpoint subnet."
  type        = string
}

variable "servicebus_private_dns_zone_id" {
  description = "The Event Hubs private endpoint zone, from the private-dns root."
  type        = string
}

variable "key_vault_id" {
  description = "Platform Prod's vault, which holds the imported flow log key."
  type        = string
}

variable "key_vault_uri" {
  type = string
}

variable "il5_baseline_assignment_id" {
  description = "The IL5 secure configuration assignment at the management group, which the exemption names."
  type        = string
}

variable "exported_tables" {
  description = "The workspace tables exported to Splunk."
  type        = list(string)
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
