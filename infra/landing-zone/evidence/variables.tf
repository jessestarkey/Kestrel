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

variable "blob_private_dns_zone_id" {
  description = "The Blob private endpoint zone, from the private-dns root."
  type        = string
}

variable "key_vault_id" {
  description = "Platform Prod's vault, which holds the evidence key."
  type        = string
}

variable "key_vault_uri" {
  type = string
}

variable "immutability_period_in_days" {
  description = "How long each artifact cannot be changed or deleted. It must match the floor in infra/policy/evidence-retention.yaml."
  type        = number

  validation {
    condition     = var.immutability_period_in_days >= 1095 && var.immutability_period_in_days <= 146000
    error_message = "The period must be at least the three-year floor, and Azure allows at most 146,000 days."
  }
}

variable "access" {
  description = "Who may reach the container, by group: append to add and read artifacts, or read alone. No group may delete an artifact or change the policy from here."
  type = map(object({
    group_object_id = string
    role            = string
  }))

  validation {
    condition     = alltrue([for a in values(var.access) : contains(["append", "read"], a.role)])
    error_message = "Each group may append or read, nothing else."
  }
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
