# Defender for Key Vault watches this subscription's vaults for unusual access, and
# continuous export writes its alerts to the security workspace, where Splunk queries
# them. DA-3.12.2, under KMP Section 5.
#
# Microsoft lists Defender for Key Vault and continuous export as generally available in
# Azure Government. The export goes to the workspace rather than through Defender XDR,
# whose integration with a DoD tenant Microsoft does not confirm (CCB-2027-075).

resource "azurerm_security_center_subscription_pricing" "key_vaults" {
  tier          = "Standard"
  resource_type = "KeyVaults"
  subplan       = "PerKeyVault"
}

# Defender CSPM assesses every resource in this subscription against the platform and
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

# The portal recognizes a workspace export only under this name.
resource "azurerm_security_center_automation" "export" {
  name                = "ExportToWorkspace"
  location            = var.location
  resource_group_name = element(split("/", module.key_vault.vault_id), 4)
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
