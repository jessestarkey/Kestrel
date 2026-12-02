# Defines and assigns KESTREL's baseline at its management group. Run once, before any
# spoke, by the Platform Team's release identity.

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
  }
}

output "assignments" {
  value = module.policy_baseline.assignment_ids
}
