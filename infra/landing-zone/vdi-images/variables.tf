variable "subscription_id" {
  description = "The VDI spoke's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"

  validation {
    condition     = contains(["usgovvirginia", "usgovarizona"], var.location)
    error_message = "KESTREL runs only in US Gov Virginia and US Gov Arizona."
  }
}

variable "key_vault_id" {
  description = "The VDI spoke's vault, which holds the imported desktop disk key."
  type        = string
}

variable "key_vault_uri" {
  type = string
}

variable "tags" {
  description = "The asset inventory's required tags."
  type        = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
