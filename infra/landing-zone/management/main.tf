# Defines and assigns KESTREL's baseline at its management group. Applied before any
# spoke, by a Tier 0 administrator from a privileged access workstation, as
# ../deploy.yaml records.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

module "policy_baseline" {
  source              = "../modules/policy-baseline"
  management_group_id = var.management_group_id
  policy_dir          = "${path.module}/../../policy/azure"

  assignments = {
    "kestrel-il5-baseline" = {
      initiative = "kestrel-il5-secure-configuration"
      parameters = { tagEffect = var.tag_effect }
    }
    "kestrel-crypto" = {
      initiative = "kestrel-crypto-baseline"
    }
    "kestrel-at-rest" = {
      initiative = "kestrel-encryption-at-rest"
    }
    # Diagnostic settings deployed where missing, so every data service, vault, registry,
    # and workspace logs to the security workspace. DE-2.2.8 and DE-2.3.5.
    "kestrel-logging" = {
      initiative = "kestrel-resource-logging"
      parameters = { logAnalytics = var.log_analytics_workspace_id }
      identity   = true
      # The roles the definitions name: Log Analytics Contributor, Monitoring Contributor,
      # and SQL Security Manager for the auditing setting.
      roles     = ["92aaf0da-9dab-42b6-94a3-d43ce8d16293", "749f88d5-cbae-40b8-bcfc-e573ddc772fa", "056cd41c-7e88-42e1-933e-88ba6a50c9c3"]
      remediate = true
    }
  }
}

output "assignments" {
  value = module.policy_baseline.assignment_ids
}
