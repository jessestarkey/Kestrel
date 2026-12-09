variable "subscription_id" {
  type = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "tenant_id" {
  type = string
}

variable "private_endpoint_subnet_id" {
  type = string
}

variable "postgres_private_dns_zone_id" {
  description = "The privatelink.postgres.database.usgovcloudapi.net zone in Platform Prod."
  type        = string

  validation {
    condition     = endswith(var.postgres_private_dns_zone_id, "/privateDnsZones/privatelink.postgres.database.usgovcloudapi.net")
    error_message = "A flexible server's private endpoint resolves through privatelink.postgres.database.usgovcloudapi.net in Azure Government."
  }
}

variable "key_vault_id" {
  type = string
}

variable "key_vault_uri" {
  type = string
}

variable "admin_group_object_id" {
  description = "The Tier 0 administrators' group, the servers' Entra ID administrator."
  type        = string
}

variable "log_analytics_workspace_id" {
  type = string
}

variable "servers" {
  description = "Each server: its PostgreSQL version, size, customer-managed key, application database, and the extensions the application needs."
  type = map(object({
    version    = string
    sku_name   = string
    storage_mb = number
    key_name   = string
    database   = string
    extensions = list(string)
  }))

  validation {
    condition     = alltrue([for s in values(var.servers) : tonumber(s.version) >= 16])
    error_message = "Use a PostgreSQL version still in standard support, 16 or later."
  }

  validation {
    condition     = alltrue([for s in values(var.servers) : startswith(s.sku_name, "GP_") || startswith(s.sku_name, "MO_")])
    error_message = "Zone-redundant high availability needs a General Purpose or Memory Optimized tier."
  }
}

variable "administrator_passwords" {
  description = "Each server's administrator password, which the pipeline reads from Key Vault. Never committed."
  type        = map(string)
  sensitive   = true
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "The state encryption passphrase, which the pipeline supplies."
  type        = string
  sensitive   = true
}
