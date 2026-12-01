variable "panorama_hostname" {
  description = "Panorama's management address, reached from Platform Prod's runners over F35."
  type        = string
}

variable "dynamic_list_urls" {
  description = "Where each owner publishes its list, by dynamic list name."
  type        = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
