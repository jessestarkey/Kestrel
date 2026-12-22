variable "subscription_id" {
  description = "The ML Prod spoke's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "apim_subnet_id" {
  description = "ML Prod's apim subnet, dedicated to the AI gateway."
  type        = string
}

variable "apim_publisher_email" {
  type = string
}

variable "tenant_id" {
  description = "KESTREL's Entra tenant, whose tokens the gateway validates."
  type        = string
}

variable "gateway_audience" {
  description = "The application ID URI callers request a token for."
  type        = string
  validation {
    condition     = startswith(var.gateway_audience, "api://")
    error_message = "The audience is the gateway's own application ID URI."
  }
}

variable "caller_app_ids" {
  description = "Each admitted principal in ai-gateway.yaml, mapped to its Entra application (client) ID."
  type        = map(string)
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
