variable "subscription_id" {
  description = "Platform Prod, where the release identity runs."
  type        = string
}

variable "management_group_id" {
  description = "The KESTREL management group."
  type        = string
}

variable "tag_effect" {
  description = "Deny from Phase 2, as CMP Section 4 sets. Audit served Phase 1 while the tags were adopted."
  type        = string
  default     = "Deny"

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

variable "tier0_approver_group_object_id" {
  description = "The KESTREL Tier 0 Identity Administrators group, from the Entra root, which approves Tier 0 role activations."
  type        = string
  default     = "00000000-0000-0000-0000-00000000a010"
}

variable "landing_zone_runner_principal_id" {
  description = "The runner-landing-zone workload identity's principal ID, from Platform Prod's spoke output workload_principal_ids."
  type        = string
  default     = "00000000-0000-0000-0000-000000000221"
}

variable "platform_prod_subscription_id" {
  description = "Platform Prod's subscription, which holds the pipeline roots' state account."
  type        = string
  default     = "00000000-0000-0000-0000-000000000004"
}

variable "tenant_root_management_group_id" {
  description = "The tenant root management group, which holds the quarantine group beside the KESTREL management group."
  type        = string
  default     = "/providers/Microsoft.Management/managementGroups/00000000-0000-0000-0000-000000000000"
}
