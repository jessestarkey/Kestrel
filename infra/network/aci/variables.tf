variable "apic_url" {
  description = "The APIC cluster's address in the data center's out-of-band network."
  type        = string
}

variable "apic_user" {
  description = "The pipeline's APIC user, which signs each request with its certificate."
  type        = string
}

variable "apic_cert_name" {
  description = "The name of the certificate registered to the APIC user."
  type        = string
}

variable "apic_private_key" {
  description = "The path of the private key the pipeline fetches from the vault for this run."
  type        = string
  sensitive   = true
}

variable "state_passphrase" {
  description = "Encrypts state and plans client-side. Supplied by the pipeline."
  type        = string
  sensitive   = true
}

variable "ldap_bind_dn" {
  description = "The read-only directory account the APIC binds with to look up administrators."
  type        = string
  default     = "CN=svc-apic-ldap,OU=Service Accounts,OU=Platform Team,OU=Teams,OU=KESTREL,DC=kestrel,DC=mil"
}

variable "ldap_bind_password" {
  description = "The bind account's password, supplied by the pipeline from CyberArk."
  type        = string
  sensitive   = true
  default     = null
}

variable "export_remote_path_dn" {
  description = "The DN of the remote location on the backup server that the nightly configuration export writes to, set at build. RC-1.3.1."
  type        = string
  default     = "uni/fabric/path-kestrel-backup-exports"
}
