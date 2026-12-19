variable "name" {
  description = "The cluster's short name, its spoke and role, such as mt1-devtest-stage."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9-]{3,30}$", var.name))
    error_message = "Use 3 to 30 lowercase letters, digits, and hyphens."
  }
}

variable "location" {
  description = "An Azure Government region inside the IL5 authorization."
  type        = string

  validation {
    condition     = contains(["usgovvirginia", "usgovarizona"], var.location)
    error_message = "KESTREL runs only in US Gov Virginia and US Gov Arizona."
  }
}

variable "kubernetes_version" {
  description = "The minor version the Configuration Control Board approved. Patches follow automatically."
  type        = string
}

variable "subnet_id" {
  description = "The spoke's aks subnet, whose route table sends everything to the hub firewalls."
  type        = string
}

variable "host_group_id" {
  description = "The spoke's regional dedicated host group, which every node pool runs on."
  type        = string

  validation {
    condition     = can(regex("/providers/Microsoft.Compute/hostGroups/", var.host_group_id))
    error_message = "Nodes must run on a dedicated host group, as IL5 requires in the US Gov regions."
  }
}

variable "private_dns_zone_id" {
  description = "The region's privatelink azmk8s.io zone, from the private-dns root."
  type        = string
}

variable "tenant_id" {
  type = string
}

variable "admin_group_object_ids" {
  description = "Entra ID groups holding cluster administration, reached only through PIM."
  type        = list(string)

  validation {
    condition     = length(var.admin_group_object_ids) > 0
    error_message = "A cluster needs an administration group, since local accounts are off."
  }
}

variable "key_vault_id" {
  description = "The spoke's vault, which holds the cluster's imported keys."
  type        = string
}

variable "key_vault_uri" {
  type = string
}

variable "etcd_key_name" {
  description = "The imported RSA key that encrypts Kubernetes secrets in etcd."
  type        = string
  default     = "aks-etcd"
}

variable "etcd_key_version" {
  description = "The etcd key's current version. KMS needs the version, so rotation updates this value."
  type        = string
}

variable "disk_key_name" {
  description = "The imported key that encrypts node disks. The disk encryption set follows its rotation."
  type        = string
  default     = "aks-disks"
}

variable "system_pool" {
  description = "The system pool, which runs only critical add-ons."
  type = object({
    vm_size    = string
    node_count = number
  })

  validation {
    condition     = var.system_pool.node_count >= 2
    error_message = "The system pool needs at least two nodes, one per fault domain."
  }
}

variable "user_pools" {
  description = "Workload pools by name, with their size, scaling range, and any taints."
  type = map(object({
    vm_size   = string
    min_count = number
    max_count = number
    taints    = optional(list(string), [])
  }))
  default = {}
}

variable "maintenance_day" {
  description = "The day node images update, staggered so stage takes an image before prod does."
  type        = string
  default     = "Sunday"
}

variable "log_analytics_workspace_id" {
  description = "The workspace that forwards to Splunk."
  type        = string
}

variable "tags" {
  description = "The asset inventory's required tags."
  type        = map(string)
}

variable "workload_identities" {
  description = "Workload identities for this cluster's pods, from infra/identity/workloads.yaml, by name."
  type = map(object({
    namespace       = string
    service_account = string
    owner           = string
  }))
  default = {}
}

variable "mesh_revision" {
  description = "The Istio add-on's control plane revision, one AKS supports in Azure Government. From asm-1-30, Istio CNI redirects traffic, so injected pods need no NET_ADMIN and meet the restricted Pod Security Standard."
  type        = string
  validation {
    condition     = can(regex("^asm-1-[0-9]+$", var.mesh_revision)) && try(tonumber(split("-", var.mesh_revision)[2]) >= 30, false)
    error_message = "Use an add-on revision of asm-1-30 or later, where Istio CNI is the default."
  }
}

variable "mesh_ca" {
  description = "The names of the mesh CA's root, chain, certificate, and key secrets in the spoke's vault, or null where the vault does not hold the mesh CA."
  type = object({
    root  = string
    chain = string
    cert  = string
    key   = string
  })
  default = null
}

variable "container_insights_streams" {
  description = "The Container Insights streams every cluster collects. DE-2.3.2 and DE-2.3.4."
  type        = list(string)
  default = [
    "Microsoft-ContainerLogV2", "Microsoft-KubeEvents", "Microsoft-KubePodInventory",
    "Microsoft-ContainerInventory", "Microsoft-KubeNodeInventory",
  ]

  validation {
    condition = alltrue([for s in ["Microsoft-ContainerLogV2", "Microsoft-KubeEvents", "Microsoft-KubePodInventory", "Microsoft-ContainerInventory"] :
    contains(var.container_insights_streams, s)])
    error_message = "Every cluster collects container output, Kubernetes events, and the pod and container inventories that name each container."
  }
}
