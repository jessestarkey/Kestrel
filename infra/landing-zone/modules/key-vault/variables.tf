variable "spoke_name" {
  description = "The spoke this vault serves, such as mt1-prod."
  type        = string

}

variable "vault_name" {
  description = "Overrides the vault's name, as the recovery vaults do. Defaults to kv-kestrel- and the spoke name."
  type        = string
  default     = null
}

variable "private_ip_address" {
  description = "The vault's private endpoint address, which infra/network/rulebase.yaml records so each spoke's NSG can admit only the vault's own users. DA-3.11.1."
  type        = string

  validation {
    condition     = can(cidrhost("${var.private_ip_address}/32", 0))
    error_message = "The vault's endpoint address must be a single IPv4 address."
  }
}

variable "location" {
  type = string
}

variable "tenant_id" {
  description = "KESTREL's Entra ID tenant."
  type        = string
}

variable "private_endpoint_subnet_id" {
  description = "The spoke's private-endpoints subnet."
  type        = string
}

variable "vault_private_dns_zone_id" {
  description = "The privatelink.vaultcore.usgovcloudapi.net zone in Platform Prod."
  type        = string
}

variable "log_analytics_workspace_id" {
  description = "The workspace that forwards to Splunk."
  type        = string
}

variable "tier0_admin_group_object_id" {
  description = "The Tier 0 identity administrators' group, made eligible for key administration."
  type        = string
}

variable "generated_keys" {
  description = "Keys the vault generates, with the operations each allows and its rotation period in days."
  type = map(object({
    type        = string
    size        = optional(number)
    operations  = list(string)
    rotate_days = number
  }))
  default = {}

  validation {
    condition     = alltrue([for k in values(var.generated_keys) : contains(["RSA-HSM", "EC-HSM"], k.type)])
    error_message = "Keys must be HSM-backed, RSA-HSM or EC-HSM."
  }

  validation {
    condition     = alltrue([for k in values(var.generated_keys) : k.type != "RSA-HSM" || coalesce(k.size, 0) >= 3072])
    error_message = "RSA keys must be 3072 bits or larger, under CNSA."
  }

  validation {
    condition     = alltrue([for k in values(var.generated_keys) : k.rotate_days <= 365])
    error_message = "Generated keys rotate at least yearly, as KMP Section 3 sets."
  }
}

variable "workload_grants" {
  description = "One grant per workload and object: a key or secret, named, with a key user role."
  type = map(object({
    principal_id = string
    object_kind  = string
    object_name  = string
    role         = string
  }))
  default = {}

  validation {
    condition     = alltrue([for g in values(var.workload_grants) : contains(["key", "secret"], g.object_kind) && g.object_name != ""])
    error_message = "Each grant names one key or one secret. No workload is granted a whole vault."
  }

  # The secret rotator alone writes secrets, and only one secret per grant, which
  # infra/identity/check_workloads.py limits to the secrets the register rotates. ID-3.6.2.
  validation {
    condition = alltrue([for g in values(var.workload_grants) : contains(
      ["Key Vault Crypto Service Encryption User", "Key Vault Crypto User", "Key Vault Secrets User"], g.role
    ) || (g.role == "Key Vault Secrets Officer" && g.object_kind == "secret")])
    error_message = "Workloads hold only user roles, or Key Vault Secrets Officer on one secret, never administration."
  }
}

variable "tags" {
  type = map(string)
}
