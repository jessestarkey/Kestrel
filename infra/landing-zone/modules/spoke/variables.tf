variable "name" {
  description = "The spoke's short name, such as mt1-prod."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9-]{3,24}$", var.name))
    error_message = "Use 3 to 24 lowercase letters, digits, and hyphens."
  }
}

variable "location" {
  description = "An Azure Government region inside the IL5 authorization."
  type        = string
  default     = "usgovvirginia"

  validation {
    condition     = contains(["usgovvirginia", "usgovarizona"], var.location)
    error_message = "KESTREL runs only in US Gov Virginia and US Gov Arizona."
  }
}

variable "address_space" {
  description = "The spoke's address range, from the program's address plan."
  type        = string
}

variable "subnets" {
  description = "Subnet names and prefixes inside the address space."
  type        = map(string)
}

variable "delegations" {
  description = "Subnets delegated to a managed service, by subnet name. NE-2.2.1."
  type        = map(string)
  default     = {}

  validation {
    condition     = alltrue([for k, v in var.delegations : contains(keys(var.subnets), k)])
    error_message = "Every delegated subnet must be one of the spoke's subnets."
  }
}

variable "dns_servers" {
  description = "The Platform Prod resolvers. Hosts may use no other resolver."
  type        = list(string)
}

variable "hub_vnet_id" {
  description = "The cloud hub's virtual network."
  type        = string
}

variable "hub_firewall_ip" {
  description = "The cloud hub firewall's internal address, the next hop for all spoke traffic."
  type        = string
}

variable "log_analytics_workspace_id" {
  description = "The workspace that forwards to Splunk."
  type        = string
}

variable "flow_log" {
  description = "Where the VNet flow log goes. Null only where no workloads run, as in the recovery key network."
  type = object({
    storage_account_id    = string
    workspace_id          = string
    workspace_region      = string
    workspace_resource_id = string
  })
  default = null
}

variable "inbound_rules" {
  description = "The spoke's inbound rules, from infra/network/nsg-rules.yaml. Each allows unless it says Deny, as a vault's rule for every other source does."
  type = list(object({
    name         = string
    priority     = number
    protocol     = string
    sources      = list(string)
    destinations = list(string)
    ports        = list(string)
    cites        = string
    access       = optional(string, "Allow")
  }))

  validation {
    condition     = alltrue([for r in var.inbound_rules : r.priority < 4096])
    error_message = "Every allow rule must sit above the deny-all rule at priority 4096."
  }

  validation {
    condition     = alltrue([for r in var.inbound_rules : contains(["Allow", "Deny"], r.access)])
    error_message = "A rule's access is Allow or Deny."
  }
}

variable "tags" {
  description = "The asset inventory's required tags."
  type        = map(string)

  validation {
    condition = alltrue([for t in ["owner-team", "segment", "environment", "classification", "mission-criticality", "recovery-objective", "exposure", "end-of-support"] :
    contains(keys(var.tags), t)])
    error_message = "Tags must include owner-team, segment, environment, classification, mission-criticality, recovery-objective, exposure, and end-of-support."
  }
}
