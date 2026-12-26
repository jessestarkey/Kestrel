# Tests for the content filter configurations, against a mock provider so they need no
# tenant. Run from infra/landing-zone/content-filters: tofu test

mock_provider "azurerm" {
  mock_data "azurerm_cognitive_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000006/resourceGroups/rg-ml-prod-ai/providers/Microsoft.CognitiveServices/accounts/oai-kestrel-ml-prod" }
  }
}

mock_provider "azurerm" {
  alias = "devtest"
  mock_data "azurerm_cognitive_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000005/resourceGroups/rg-ml-devtest-ai/providers/Microsoft.CognitiveServices/accounts/oai-kestrel-ml-devtest" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "both_accounts_carry_every_configuration" {
  command = plan

  assert {
    condition     = keys(azurerm_cognitive_account_rai_policy.prod) == keys(azurerm_cognitive_account_rai_policy.devtest) && contains(keys(azurerm_cognitive_account_rai_policy.prod), "kestrel-standard") && contains(keys(azurerm_cognitive_account_rai_policy.prod), "kestrel-isr")
    error_message = "ML Dev/Test carries exactly the configurations ML Prod serves."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_cognitive_account_rai_policy.prod : p.mode == "Default" && p.base_policy_name == "Microsoft.Default"])
    error_message = "Every configuration filters synchronously from the provider's default base."
  }
}

run "the_standard_configuration_blocks_every_harm_category" {
  command = plan

  assert {
    condition     = alltrue([for f in azurerm_cognitive_account_rai_policy.prod["kestrel-standard"].content_filter : f.filter_enabled && f.block_enabled])
    error_message = "The standard configuration enables and blocks every filter."
  }
  assert {
    condition     = length([for f in azurerm_cognitive_account_rai_policy.prod["kestrel-standard"].content_filter : f if contains(["Hate", "Sexual", "Selfharm", "Violence"], f.name) && f.severity_threshold == "Medium"]) == 8
    error_message = "Each harm category blocks at medium severity on prompts and completions."
  }
}

run "the_isr_configuration_only_annotates_violence" {
  command = plan

  assert {
    condition     = alltrue([for f in azurerm_cognitive_account_rai_policy.prod["kestrel-isr"].content_filter : f.filter_enabled && (f.block_enabled || f.name == "Violence")])
    error_message = "The ISR configuration loosens nothing but violence, and keeps every filter running."
  }
  assert {
    condition     = length([for f in azurerm_cognitive_account_rai_policy.devtest["kestrel-isr"].content_filter : f if f.name == "Violence" && !f.block_enabled]) == 2
    error_message = "Violence is annotated on prompts and completions, as Microsoft's approval grants."
  }
  assert {
    condition     = length([for f in azurerm_cognitive_account_rai_policy.prod["kestrel-isr"].content_filter : f if f.name == "Jailbreak" && f.block_enabled]) == 1
    error_message = "Prompt Shields still block direct attacks for the ISR callers."
  }
}
