variable "panorama_hostname" {
  description = "The IT/OT DMZ's Panorama, reached from Platform Prod's runners over F35."
  type        = string
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "extended_sites" {
  description = "Operating sites whose maintenance window has an approved extension tonight, ID-4.5.5. The pipeline sets it only from an approved extension, and it is empty otherwise."
  type        = list(string)
  default     = []
}
