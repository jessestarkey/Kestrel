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

variable "ldap_bind_dn" {
  description = "The read-only directory account the firewalls bind with to look up administrators."
  type        = string
  default     = "CN=svc-panos-ldap,OU=Service Accounts,OU=Platform Team,OU=Teams,OU=KESTREL,DC=kestrel,DC=mil"
}

variable "ldap_bind_password" {
  description = "The bind account's password, supplied by the pipeline from CyberArk."
  type        = string
  sensitive   = true
  default     = null
}
