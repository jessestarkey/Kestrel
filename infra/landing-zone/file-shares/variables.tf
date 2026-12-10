variable "subscription_id" {
  type = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "private_endpoint_subnet_id" {
  type = string
}

variable "file_private_dns_zone_id" {
  description = "The privatelink.file.core.usgovcloudapi.net zone in Platform Prod."
  type        = string

  validation {
    condition     = endswith(var.file_private_dns_zone_id, "/privateDnsZones/privatelink.file.core.usgovcloudapi.net")
    error_message = "An Azure Files private endpoint resolves through privatelink.file.core.usgovcloudapi.net in Azure Government."
  }
}

variable "key_vault_id" {
  type = string
}

variable "key_vault_uri" {
  type = string
}

variable "log_analytics_workspace_id" {
  type = string
}

variable "shares" {
  description = "Each NFS share: its storage account, its share name and size, and its customer-managed key."
  type = map(object({
    account_name = string
    share_name   = string
    quota_gb     = number
    key_name     = string
  }))

  validation {
    condition     = alltrue([for s in values(var.shares) : s.quota_gb >= 100])
    error_message = "A Premium NFS share is provisioned at 100 GiB or more."
  }
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "The state encryption passphrase, which the pipeline supplies."
  type        = string
  sensitive   = true
}
