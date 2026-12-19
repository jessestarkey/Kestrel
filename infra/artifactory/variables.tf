variable "artifactory_url" {
  description = "Artifactory's address in Platform Prod, reached from the release runner."
  type        = string
  default     = "https://artifactory.kestrel.mil"
}

variable "ironbank_username" {
  description = "The Iron Bank service account Artifactory pulls hardened images with."
  type        = string
}

variable "ironbank_token" {
  description = "That account's token. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "splunk_hec_token" {
  description = "The HTTP Event Collector token for registry events. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
