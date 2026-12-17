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

variable "sign_in_groups" {
  description = "Object IDs of the groups the sign-in policies name, synchronized from Active Directory: vendor_users, partner_users, performer_users, and program_office_users. The break-glass group is cloud-only and built in break-glass.tf."
  type        = map(string)

  validation {
    condition     = alltrue([for g in ["vendor_users", "partner_users", "performer_users", "program_office_users"] : contains(keys(var.sign_in_groups), g)])
    error_message = "The vendor, partner, performer, and program office groups must all be named."
  }
}

variable "notice_agreement_id" {
  description = "The terms of use agreement holding the DoD notice and consent banner, created by a Tier 0 administrator from banner/dod-notice-and-consent.txt."
  type        = string
}

variable "policy_state" {
  description = "Conditional Access state. Report-only first, so sign-in logs show the effect before enforcement."
  type        = string
  default     = "enabled"

  validation {
    condition     = contains(["enabled", "enabledForReportingButNotEnforced"], var.policy_state)
    error_message = "A policy is either enforced or in report-only mode, never disabled."
  }
}

variable "tier_account_groups" {
  description = "Object IDs of each tier's administrator account groups, synchronized from Active Directory: tier0_accounts and tier1_accounts."
  type        = map(string)
}

variable "splunk_inputs_certificate" {
  description = "The PEM public certificate the Splunk heavy forwarder signs in with, from a GitLab file variable. Null until the program PKI issues it."
  type        = string
  default     = null
}

variable "vdi_access" {
  description = "Each VDI host pool's access package: the bundle groups that may request it and the group that approves and reviews it, synchronized from Active Directory. ID-1.7."
  type = map(object({
    requestor_group_ids = list(string)
    approver_group_id   = string
  }))

  validation {
    condition     = alltrue([for p in values(var.vdi_access) : !contains(p.requestor_group_ids, p.approver_group_id)])
    error_message = "A pool's approvers are never among the groups that request it."
  }
}

variable "workload_principal_ids" {
  description = "The principal ID of each workload identity with Graph roles in ../workloads.yaml, from Platform Prod's spoke output workload_principal_ids. AP-4.3.2."
  type        = map(string)
}

variable "global_admin_apply" {
  description = "True only when the break-glass custodians apply the root as Global Administrator, for the settings no other role may change. ID-1.5.3."
  type        = bool
  default     = false
}
