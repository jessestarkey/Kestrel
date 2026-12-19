variable "subscription_id" {
  description = "The DMZ spoke's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "edge_subnet_id" {
  description = "The DMZ's edge subnet, dedicated to the gateway."
  type        = string
}

variable "frontend_ip" {
  description = "The gateway's private frontend address, behind the cloud hub."
  type        = string
}

variable "certificate_secret_id" {
  description = "The DoD PKI server certificate, held in the DMZ spoke's Key Vault."
  type        = string
}

variable "trusted_root_secret_id" {
  description = "The program root certificate, held in the DMZ spoke's Key Vault. Versionless, so the gateway follows the root when it is renewed."
  type        = string
  validation {
    condition     = can(regex("^https://[a-z0-9-]+\\.vault\\.usgovcloudapi\\.net/secrets/[A-Za-z0-9-]+$", var.trusted_root_secret_id))
    error_message = "Use a versionless secret ID in an Azure Government Key Vault."
  }
}

variable "cipher_suites" {
  description = "TLS 1.2 cipher suites. TLS 1.3 suites are always on. CNSA allows only AES-256-GCM with SHA-384."
  type        = list(string)

  validation {
    condition     = alltrue([for c in var.cipher_suites : endswith(c, "_AES_256_GCM_SHA384")])
    error_message = "Only AES-256-GCM suites with SHA-384 meet CNSA."
  }
}

variable "apps" {
  description = "Each user-facing application: its public host name, its internal backend, its health path, and its request rate limit."
  type = map(object({
    host                = string
    backend             = string
    health_path         = string
    requests_per_minute = number
    phase               = number
    tls                 = optional(string, "1.3")
    # Who writes the code a browser runs: first-party for KESTREL's own web applications,
    # vendor for a COTS product that sets its own policy, none for an API. AP-2.9.2.
    client_code = optional(string, "vendor")
  }))

  validation {
    condition     = alltrue([for a in values(var.apps) : contains(["1.3", "1.2"], a.tls)])
    error_message = "Each application takes TLS 1.3, or TLS 1.2 with CNSA suites while its clients move."
  }

  validation {
    condition     = alltrue([for a in values(var.apps) : endswith(a.backend, ".az.kestrel.mil")])
    error_message = "Backends are internal names in a spoke's private zone, never public addresses."
  }

  validation {
    condition     = alltrue([for a in values(var.apps) : contains(["first-party", "vendor", "none"], a.client_code)])
    error_message = "Each application's client code is first-party, vendor, or none."
  }
}

variable "log_analytics_workspace_id" {
  type = string
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "apim_subnet_id" {
  description = "The DMZ's apim subnet, which API Management is injected into in internal mode."
  type        = string
}

variable "apim_publisher_email" {
  description = "The Platform Team's address API Management shows as its publisher. KESTREL runs no mail service, so nothing is sent to it."
  type        = string
}
