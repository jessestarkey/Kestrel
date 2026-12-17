variable "panorama_hostname" {
  description = "The IT/OT DMZ's Panorama, reached from Platform Prod's runners over F35."
  type        = string
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
