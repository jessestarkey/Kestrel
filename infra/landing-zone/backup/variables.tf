variable "subscription_id" {
  description = "Platform Prod's subscription."
  type        = string
}

variable "recovery_private_endpoint_subnet_id" {
  description = "The private endpoint subnet of the recovery network in US Gov Arizona, from the recovery-keys root."
  type        = string
}

variable "blob_private_dns_zone_id" {
  description = "The Blob private endpoint zone, from the private-dns root."
  type        = string
}

variable "recovery_key_vault_id" {
  description = "Platform Prod's recovery vault in US Gov Arizona, which holds the backup key."
  type        = string
}

variable "recovery_key_vault_uri" {
  type = string
}

variable "veeam_principal_id" {
  description = "The object ID of the Entra ID application the Veeam backup server signs in with."
  type        = string
}

variable "workload_principal_ids" {
  description = "Each registered workload identity's principal ID, as in spokes/common.tfvars."
  type        = map(string)
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
