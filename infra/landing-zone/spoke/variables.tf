variable "subscription_id" {
  description = "The spoke's own subscription."
  type        = string
}

variable "name" {
  type = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "address_space" {
  type = string
}

variable "subnets" {
  type = map(string)
}

variable "delegations" {
  type    = map(string)
  default = {}
}

variable "dns_servers" {
  type = list(string)
}

variable "hub_vnet_id" {
  type = string
}

variable "hub_firewall_ip" {
  type = string
}

variable "log_analytics_workspace_id" {
  type = string
}

variable "tags" {
  type = map(string)
}

variable "tenant_id" {
  type = string
}

variable "vault_private_dns_zone_id" {
  type = string
}

variable "tier0_admin_group_object_id" {
  type = string
}

variable "generated_keys" {
  type    = any
  default = {}
}

variable "held_secrets" {
  description = "Secrets the spoke's vault holds that are imported rather than generated, with what each one is. Grants on them come from infra/identity/workloads.yaml."
  type        = map(string)
  default     = {}
}

variable "workload_grants" {
  type    = any
  default = {}
}

variable "workload_principal_ids" {
  description = "Each registered workload identity's principal ID, from Platform Prod's spoke output, by name."
  type        = map(string)
}

variable "flow_log" {
  description = "The flow log storage and the workspace's traffic analytics details, from the logging root."
  type = object({
    storage_account_id    = string
    workspace_id          = string
    workspace_region      = string
    workspace_resource_id = string
  })
}

variable "recovery_private_endpoint_subnet_id" {
  description = "The recovery key network's private endpoint subnet in US Gov Arizona, from the recovery-keys root."
  type        = string
}

variable "host_groups" {
  description = "The subscription's dedicated host groups. Every virtual machine and node pool runs on them, as IL5 requires in the US Gov regions."
  type        = any
  default     = {}
}

variable "hosts" {
  type    = any
  default = {}
}

variable "clusters" {
  description = "The spoke's AKS clusters, each built on the shared baseline."
  type = map(object({
    system_pool      = object({ vm_size = string, node_count = number })
    user_pools       = optional(any, {})
    etcd_key_version = string
    maintenance_day  = optional(string, "Sunday")
  }))
  default = {}
}

variable "kubernetes_version" {
  description = "The AKS minor version the Configuration Control Board approved."
  type        = string
}

variable "aks_private_dns_zone_id" {
  type = string
}

variable "cluster_admin_group_object_id" {
  description = "The owning team's PIM-eligible cluster administration group."
  type        = string
  default     = null
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "mesh_revision" {
  description = "The Istio add-on revision every cluster runs."
  type        = string
}

variable "mesh_ca" {
  description = "The mesh CA's secrets in this spoke's vault, where it holds them."
  type = object({
    root  = string
    chain = string
    cert  = string
    key   = string
  })
  default = null
}

variable "security_contact" {
  description = "The monitored role addresses and phone Defender for Cloud notifies. RS-1.4.1."
  type = object({
    emails = list(string)
    phone  = string
  })

  validation {
    condition     = length(var.security_contact.emails) >= 2
    error_message = "The contact names the Security Team's address and the CSSP's operations center."
  }
}

# DI-5.2.6. The most each storage account may scan for malware in a month, in GB. A
# month that reaches it stops scanning, and Defender raises a recommendation.
variable "malware_scanning_cap_gb" {
  description = "Monthly on-upload malware scanning cap per storage account, in GB."
  type        = number
  default     = 5000

  validation {
    condition     = var.malware_scanning_cap_gb > 0
    error_message = "A cap of zero or less would scan nothing or without limit."
  }
}

variable "ai_threat_protection" {
  description = "Whether Defender for AI Services is on. It stays false until the modified abuse monitoring approval is confirmed to hold with it (DE-1.1.1)."
  type        = bool
  default     = false
}
