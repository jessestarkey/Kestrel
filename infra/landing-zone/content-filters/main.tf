# Azure OpenAI content filter configurations. AI-8.9.1, from
# infra/model-serving/content-filters.yaml.
#
# Every configuration in the register is created on both Azure OpenAI accounts, so ML
# Dev/Test serves what ML Prod does and the bypass tests run against the real
# settings. The AI gateway names one configuration on every chat call in the x-policy-id
# header, by principal, so the ISR configuration reaches only the use cases Microsoft's
# approval names. The accounts and their deployments already exist and are read here.
# check_content_filters.py holds the register to the approval.

provider "azurerm" {
  features {}
  environment     = "usgovernment"
  subscription_id = var.prod_subscription_id
}

provider "azurerm" {
  alias = "devtest"
  features {}
  environment     = "usgovernment"
  subscription_id = var.devtest_subscription_id
}

locals {
  reg      = yamldecode(file("${path.module}/../../model-serving/content-filters.yaml"))
  prod     = [for name, a in local.reg.accounts : name if a.spoke == "ml-prod"][0]
  devtest  = [for name, a in local.reg.accounts : name if a.spoke == "ml-devtest"][0]
  policies = local.reg.policies
}

data "azurerm_cognitive_account" "prod" {
  name                = local.prod
  resource_group_name = local.reg.accounts[local.prod].resource_group
}

data "azurerm_cognitive_account" "devtest" {
  provider            = azurerm.devtest
  name                = local.devtest
  resource_group_name = local.reg.accounts[local.devtest].resource_group
}

resource "azurerm_cognitive_account_rai_policy" "prod" {
  for_each             = local.policies
  name                 = each.key
  cognitive_account_id = data.azurerm_cognitive_account.prod.id
  base_policy_name     = each.value.base
  mode                 = each.value.mode
  tags                 = var.tags

  dynamic "content_filter" {
    for_each = each.value.filters
    content {
      name               = content_filter.value.name
      source             = content_filter.value.source
      severity_threshold = content_filter.value.severity
      filter_enabled     = content_filter.value.enabled
      block_enabled      = content_filter.value.blocking
    }
  }

  lifecycle {
    precondition {
      condition     = contains(keys(local.policies), local.reg.default_policy)
      error_message = "The default configuration is one the register defines."
    }
  }
}

resource "azurerm_cognitive_account_rai_policy" "devtest" {
  provider             = azurerm.devtest
  for_each             = local.policies
  name                 = each.key
  cognitive_account_id = data.azurerm_cognitive_account.devtest.id
  base_policy_name     = each.value.base
  mode                 = each.value.mode
  tags                 = var.tags

  dynamic "content_filter" {
    for_each = each.value.filters
    content {
      name               = content_filter.value.name
      source             = content_filter.value.source
      severity_threshold = content_filter.value.severity
      filter_enabled     = content_filter.value.enabled
      block_enabled      = content_filter.value.blocking
    }
  }
}
