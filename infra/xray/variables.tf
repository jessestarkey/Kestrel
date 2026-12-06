variable "xray_url" {
  description = "Xray's address, beside Artifactory in Platform Prod."
  type        = string
  default     = "https://artifactory.kestrel.mil/xray"
}

variable "xray_access_token" {
  description = "An access token for Xray's administration API. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
