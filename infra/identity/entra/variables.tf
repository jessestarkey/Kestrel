variable "tenant_id" {
  description = "KESTREL's Entra ID tenant in Azure Government."
  type        = string
}

variable "units" {
  description = "One administrative unit per team, plus external parties and Tier 0, each with the group that administers its accounts."
  type = map(object({
    description     = string
    administered_by = string
    hidden          = optional(bool, false)
  }))

  validation {
    condition     = alltrue([for k, u in var.units : k == "Tier 0" || u.administered_by != "KESTREL Tier 0 Identity Administrators"])
    error_message = "Only the Tier 0 unit is administered by the Tier 0 identity administrators."
  }

  validation {
    condition     = var.units["Tier 0"].administered_by == "KESTREL Tier 0 Identity Administrators"
    error_message = "The Tier 0 unit must be administered only by the Tier 0 identity administrators."
  }
}

variable "admin_groups" {
  description = "Role-assignable groups that administer accounts, by name."
  type        = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
