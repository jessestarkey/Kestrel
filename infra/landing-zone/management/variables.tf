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

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
