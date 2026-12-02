variable "subscription_id" {
  description = "Platform Prod, where the release identity runs."
  type        = string
}

variable "management_group_id" {
  description = "The KESTREL management group."
  type        = string
}

variable "tag_effect" {
  description = "Audit in Phase 1, Deny from Phase 2."
  type        = string
  default     = "Audit"

  validation {
    condition     = contains(["Audit", "Deny"], var.tag_effect)
    error_message = "Use Audit or Deny."
  }
}

variable "log_analytics_workspace_id" {
  description = "The security workspace, which exports to Splunk."
  type        = string
  default     = "/subscriptions/00000000-0000-0000-0000-000000000004/resourceGroups/rg-plat-prod-logging/providers/Microsoft.OperationalInsights/workspaces/law-kestrel-security"
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
