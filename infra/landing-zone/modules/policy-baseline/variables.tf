variable "management_group_id" {
  description = "The KESTREL management group, which every spoke subscription sits beneath."
  type        = string
}

variable "policy_dir" {
  description = "The directory holding definitions/ and initiatives/ as JSON."
  type        = string
}

variable "location" {
  description = "Region for the assignments' metadata."
  type        = string
  default     = "usgovvirginia"
}

variable "assignments" {
  description = "Initiatives to assign at the management group, keyed by assignment name (24 characters at most)."
  type = map(object({
    initiative = string
    parameters = optional(map(any), {})
    # An initiative that deploys or modifies resources needs an identity, the roles its
    # definitions name, and remediation tasks for resources that existed before it.
    identity  = optional(bool, false)
    roles     = optional(list(string), [])
    remediate = optional(bool, false)
  }))

  validation {
    condition     = alltrue([for k in keys(var.assignments) : length(k) <= 24])
    error_message = "Management group assignment names are limited to 24 characters."
  }
}
