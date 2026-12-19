variable "subscription_id" {
  description = "The hub's own subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "address_space" {
  type = string
}

variable "subnets" {
  description = "The hub's subnets. GatewaySubnet must keep Azure's required name."
  type        = map(string)

  validation {
    condition     = alltrue([for s in ["management", "untrust", "trust", "GatewaySubnet"] : contains(keys(var.subnets), s)])
    error_message = "The hub needs management, untrust, trust, and GatewaySubnet subnets."
  }
}

variable "firewall_ip" {
  description = "The load balancer's address on the trust subnet, every spoke's next hop."
  type        = string
}

variable "firewall_size" {
  description = "The firewalls' VM size, from the family the hub's dedicated hosts run. The inherited control check confirms VM-Series supports it."
  type        = string
}

variable "host_sku" {
  description = "The hub's dedicated host SKU, which fixes the VM family the firewalls can use."
  type        = string
  default     = "DSv5-Type1"
}

variable "vmseries_version" {
  description = "The VM-Series image version, pinned to the release the Configuration Control Board approved."
  type        = string
}

variable "bootstrap" {
  description = "VM-Series bootstrap settings that register each firewall with Panorama. Supplied by the pipeline."
  type        = string
  sensitive   = true
}

variable "admin_ssh_public_key" {
  description = "The break-glass administrator's public key. Day-to-day administration goes through Panorama and CyberArk."
  type        = string
}

variable "dns_servers" {
  type = list(string)
}

variable "spokes" {
  description = "Each spoke's subscription and address range, from its file in ../spokes."
  type = map(object({
    subscription_id = string
    address_space   = string
  }))
}

variable "tags" {
  type = map(string)
}

variable "tenant_id" {
  type = string
}

variable "tier0_admin_group_object_id" {
  type = string
}

variable "vault_private_dns_zone_id" {
  type = string
}

variable "log_analytics_workspace_id" {
  description = "The workspace that forwards to Splunk."
  type        = string
}

variable "vault_private_endpoint_subnet_id" {
  description = "Platform Prod's private endpoint subnet, where the hub vault's endpoint sits."
  type        = string
}

variable "recovery_private_endpoint_subnet_id" {
  description = "The recovery key network's private endpoint subnet in US Gov Arizona."
  type        = string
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

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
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
