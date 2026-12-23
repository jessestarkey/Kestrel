variable "subscription_id" {
  description = "The Mission Team 2 Prod spoke's subscription."
  type        = string
}

variable "location" {
  type    = string
  default = "usgovvirginia"
}

variable "agent_tools_subnet_id" {
  description = "Mission Team 2 Prod's agent-tools subnet, delegated to Container Instances."
  type        = string
  validation {
    condition     = endswith(var.agent_tools_subnet_id, "/subnets/agent-tools")
    error_message = "The tools run only in the agent-tools subnet."
  }
}

variable "key_vault_id" {
  description = "Mission Team 2 Prod's vault, whose cmk-data key the tool groups use."
  type        = string
}

variable "key_vault_key_id" {
  description = "The cmk-data key's current version URI. Container Instances takes a versioned key, so the key job's rotation sets it and the pipeline re-applies the root."
  type        = string
  validation {
    condition     = startswith(var.key_vault_key_id, "https://kv-kestrel-mt2-prod.") && strcontains(var.key_vault_key_id, "/keys/cmk-data/")
    error_message = "The tool groups are encrypted under Mission Team 2 Prod's cmk-data key."
  }
}

variable "registry_server" {
  type    = string
  default = "artifactory.kestrel.mil"
  validation {
    condition     = var.registry_server == "artifactory.kestrel.mil"
    error_message = "Tool images come only from Artifactory."
  }
}

variable "registry_username" {
  description = "Artifactory's read-only pull account for Mission Team 2's images."
  type        = string
}

variable "registry_password" {
  description = "The pull account's token. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}

variable "tool_release" {
  description = "The signed release of the tool images, which the release pipeline sets."
  type        = string
}

variable "binding_key_version" {
  description = "The version of the agent-tool-binding key whose public half the images carry."
  type        = string
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
