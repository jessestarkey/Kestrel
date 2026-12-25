variable "subscription_id" {
  description = "Platform Prod's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "private_endpoint_subnet_id" {
  description = "Platform Prod's private endpoint subnet."
  type        = string
}

variable "servicebus_private_dns_zone_id" {
  description = "The Event Hubs private endpoint zone, from the private-dns root."
  type        = string
}

variable "monitor_private_dns_zone_ids" {
  description = "The Azure Monitor private link zones, from the private-dns root."
  type        = list(string)

  # Microsoft's Government zone list for Azure Monitor (subresource azuremonitor).
  validation {
    condition = alltrue([for z in ["privatelink.monitor.azure.us", "privatelink.adx.monitor.azure.us", "privatelink.oms.opinsights.azure.us", "privatelink.ods.opinsights.azure.us", "privatelink.agentsvc.azure-automation.us", "privatelink.blob.core.usgovcloudapi.net"] :
    anytrue([for id in var.monitor_private_dns_zone_ids : endswith(id, "/privateDnsZones/${z}")])])
    error_message = "The Azure Monitor private endpoint needs all six of its Azure Government zones."
  }
}

variable "key_vault_id" {
  description = "Platform Prod's vault, which holds the imported flow log key."
  type        = string
}

variable "key_vault_uri" {
  type = string
}

variable "il5_baseline_assignment_id" {
  description = "The IL5 secure configuration assignment at the management group, which the exemption names."
  type        = string
}

variable "exported_tables" {
  description = "The workspace tables exported to Splunk."
  type        = list(string)
}

variable "entra_log_categories" {
  description = "The Entra ID log categories the tenant sends to the security workspace."
  type        = list(string)
  validation {
    condition     = alltrue([for c in ["SignInLogs", "NonInteractiveUserSignInLogs", "ServicePrincipalSignInLogs", "ManagedIdentitySignInLogs", "AuditLogs", "RiskyUsers", "UserRiskEvents", "RiskyServicePrincipals", "ServicePrincipalRiskEvents"] : contains(var.entra_log_categories, c)])
    error_message = "Every sign-in category, the audit log, and the risk categories identity threat detection reads (DE-1.8.5) must be sent."
  }
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "splunk_inputs_principal_id" {
  description = "The object ID of the Splunk cloud log inputs service principal, from the Entra root's output."
  type        = string
}

variable "break_glass_alert_recipients" {
  description = "Who the direct cloud break-glass alert emails, by name: the Security Team on-call and the CSSP. AMP Section 11."
  type        = map(string)

  validation {
    condition     = alltrue([for r in ["security-team-on-call", "cssp"] : contains(keys(var.break_glass_alert_recipients), r)])
    error_message = "The break-glass alert must reach both the Security Team on-call and the CSSP."
  }
}

variable "apm_publishers" {
  description = "Each first-party service's publisher identity, by service name, from infra/logging/coverage.yaml apm. DE-2.4.6."
  type        = map(string)
}
