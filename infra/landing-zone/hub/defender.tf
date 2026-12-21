# Defender for Key Vault watches the hub subscription's vaults, and continuous export
# writes its alerts to the security workspace, as in every spoke. DA-3.12.2, under KMP
# Section 5. See the spoke root's defender.tf for the reasoning.

resource "azurerm_security_center_subscription_pricing" "key_vaults" {
  tier          = "Standard"
  resource_type = "KeyVaults"
  subplan       = "PerKeyVault"
}

# Defender CSPM assesses every resource in the hub subscription against the platform and
# storage baselines, which the configuration drift job reads (DI-4.4 to DI-4.6). Its
# agentless scanning reads each virtual machine's disk from a snapshot for plaintext
# secrets, and its sensitive data discovery samples storage for credentials, with no
# agent on either (ID-3.5.1 and ID-3.5.2). NOTIONAL: both extensions' availability in
# Azure Government is confirmed on the live tenant.
resource "azurerm_security_center_subscription_pricing" "cspm" {
  tier          = "Standard"
  resource_type = "CloudPosture"

  extension {
    name = "AgentlessVmScanning"
  }

  extension {
    name = "SensitiveDataDiscovery"
  }
}

# Defender for Resource Manager watches every management operation in the hub
# subscription, as in every spoke. DE-1.1.1. See the spoke root's defender.tf.
resource "azurerm_security_center_subscription_pricing" "resource_manager" {
  tier          = "Standard"
  resource_type = "Arm"
  subplan       = "PerSubscription"
}
resource "azurerm_security_center_automation" "export" {
  name                = "ExportToWorkspace"
  location            = var.location
  resource_group_name = azurerm_resource_group.hub.name
  scopes              = ["/subscriptions/${var.subscription_id}"]
  tags                = var.tags

  action {
    type        = "loganalytics"
    resource_id = var.log_analytics_workspace_id
  }

  source {
    event_source = "Alerts"
  }

  # The recommendations, among them each machine's secrets findings, which Splunk's
  # secret_findings query reads. ID-3.5.1.
  source {
    event_source = "Assessments"
  }
}

# The subscription's security contact is the Security Team's monitored address and the
# CSSP's operations center, never a person, so Microsoft's notices reach someone on every
# shift. Subscription owners are not mailed, since they are named people. RS-1.4.1, with
# the contacts held to infra/response/contacts.yaml. Only the name default is accepted.
resource "azurerm_security_center_contact" "security_team" {
  name                = "default"
  email               = join(";", var.security_contact.emails)
  phone               = var.security_contact.phone
  alert_notifications = true
  alerts_to_admins    = false
}
