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

# Threat detection for the subscription's data services. DA-1.4.1, under DMP Section 2.
# Defender for Storage watches each storage account, Defender for SQL each Azure SQL
# database, and Defender for open-source relational databases each PostgreSQL flexible
# server. Each plan bills only for the resources a subscription holds, so every spoke
# enables all three and a new store is watched from its first write. Microsoft lists
# each plan as generally available in Azure Government. Its sensitive data threat
# detection is not, so the storage plan runs without that extension. Their alerts leave
# through the same continuous export as Key Vault's.
#
# On-upload malware scanning checks every blob written to the subscription's storage
# accounts, such as the source repository's uploads, before anyone else downloads it. A
# malicious blob is tagged and raises an alert through the same export. DI-5.2.6, under
# infra/endpoint/upload-scanning.yaml. Microsoft lists malware scanning as generally
# available in Azure Government. The cap bounds each account's scanning a month.
resource "azurerm_security_center_subscription_pricing" "data_services" {
  for_each      = toset(["StorageAccounts", "SqlServers", "OpenSourceRelationalDatabases"])
  tier          = "Standard"
  resource_type = each.key
  subplan       = each.key == "StorageAccounts" ? "DefenderForStorageV2" : null

  dynamic "extension" {
    for_each = each.key == "StorageAccounts" ? ["OnUploadMalwareScanning"] : []
    content {
      name = extension.value
      additional_extension_properties = {
        CapGBPerMonthPerStorageAccount = tostring(var.malware_scanning_cap_gb)
        BlobScanResultsOptions         = "BlobIndexTags"
      }
    }
  }
}

# Defender for Containers on every cluster in the subscription. Its sensor, which the AKS
# module deploys, detects malicious processes, container escapes, and malware in running
# containers, and its alerts leave through the same export. DI-5.2.5 and DE-2.3.2. Microsoft lists the
# plan, its runtime protection, and its agentless discovery as generally available in
# Azure Government. NOTIONAL: the extension names are confirmed on the live tenant.
resource "azurerm_security_center_subscription_pricing" "containers" {
  tier          = "Standard"
  resource_type = "Containers"

  extension {
    name = "ContainerSensor"
  }

  extension {
    name = "AgentlessDiscoveryForKubernetes"
  }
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

# Defender for Resource Manager watches every management operation in the subscription,
# whether made in the portal, the CLI, or a pipeline, for suspicious control plane
# activity such as an unusual role grant or a known attack toolkit. Its alerts leave
# through the same export. DE-1.1.1, under infra/detection/native.yaml. Microsoft lists
# the plan as generally available in Azure Government.
resource "azurerm_security_center_subscription_pricing" "resource_manager" {
  tier          = "Standard"
  resource_type = "Arm"
  subplan       = "PerSubscription"
}

# Defender for AI Services watches the subscription's Azure OpenAI deployments for prompt
# attacks and data leakage. It stays off until GV-5.12's annual confirmation shows it
# works under the modified abuse monitoring approval, which Microsoft's documentation does
# not address. DE-1.1.1, under infra/detection/native.yaml.
resource "azurerm_security_center_subscription_pricing" "ai_services" {
  count         = var.ai_threat_protection ? 1 : 0
  tier          = "Standard"
  resource_type = "AI"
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
