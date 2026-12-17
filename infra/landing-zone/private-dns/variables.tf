variable "subscription_id" {
  description = "Platform Prod's subscription, which holds the shared DNS."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "resolver_vnet_id" {
  description = "Platform Prod's virtual network, where the Infoblox resolvers sit."
  type        = string
}

variable "private_endpoint_zones" {
  description = "The private endpoint zones KESTREL uses, as Microsoft publishes them for Azure Government."
  type        = list(string)

  validation {
    condition     = alltrue([for z in var.private_endpoint_zones : startswith(z, "privatelink.") || startswith(z, "privatelink-global.") || strcontains(z, ".privatelink.")])
    error_message = "Only privatelink zones belong in this list. Public zones are never hosted in Azure DNS."
  }
}

variable "spokes" {
  description = "The spokes, each of which gets an internal zone."
  type        = list(string)
}

variable "internal_suffix" {
  description = "The internal-only parent of the spoke zones, never delegated publicly."
  type        = string
  default     = "az.kestrel.mil"
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
