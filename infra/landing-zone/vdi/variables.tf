variable "subscription_id" {
  description = "The VDI spoke's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"

  validation {
    condition     = contains(["usgovvirginia", "usgovarizona"], var.location)
    error_message = "KESTREL runs only in US Gov Virginia and US Gov Arizona."
  }
}

variable "spoke_vnet_id" {
  description = "The VDI spoke's virtual network, which holds one subnet per pool."
  type        = string
}

variable "broker_subnet_id" {
  description = "The DMZ's VDI broker subnet, where every private endpoint sits."
  type        = string
}

variable "private_dns_zone_ids" {
  description = "The Azure Virtual Desktop private DNS zones, from the private-dns root."
  type        = object({ wvd = string, wvd_global = string })
}

variable "pool_user_group_ids" {
  description = "Each pool's user group, from the Entra root's access packages."
  type        = map(string)

  validation {
    condition     = alltrue([for k in keys(yamldecode(file("${path.module}/../../network/remote-access.yaml")).host_pools) : contains(keys(var.pool_user_group_ids), k)])
    error_message = "Every host pool in remote-access.yaml needs its user group."
  }
}

variable "host_group_id" {
  description = "The VDI spoke's desktops host group, so every session host runs on a dedicated host."
  type        = string
}

variable "image_id" {
  description = "The gallery's hardened image version the session hosts boot from."
  type        = string
}

variable "disk_encryption_set_id" {
  description = "The desktop disk encryption set, from the vdi-images root."
  type        = string
}

variable "session_host_size" {
  type    = string
  default = "Standard_D8s_v5"
}

variable "session_host_build_password" {
  description = "The build account's password, from Key Vault. Windows LAPS replaces it after the build."
  type        = string
  sensitive   = true
}

variable "agent_source" {
  description = "Artifactory's mirror of the desktop agent installers, reached over F51."
  type        = string
}

variable "registration_expires" {
  description = "When the pools' registration tokens expire, set by the pipeline to a few hours ahead."
  type        = string
}

variable "tags" {
  description = "The asset inventory's required tags."
  type        = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "log_analytics_workspace_id" {
  description = "The security workspace, which the host pools and the workspace send their diagnostics to."
  type        = string
}
