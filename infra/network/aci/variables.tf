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
