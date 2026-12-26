# Tests for the AI gateway, against a mock provider so they need no tenant.
# Run from infra/landing-zone/ai-gateway: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_api_management" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000006/resourceGroups/rg-ml-prod-ai-gateway/providers/Microsoft.ApiManagement/service/apim-kestrel-ai" }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_gateway_is_private_only" {
  command = plan

  assert {
    condition     = azurerm_api_management.gateway.virtual_network_type == "Internal" && azurerm_api_management.gateway.public_network_access_enabled == false
    error_message = "The AI gateway is injected in internal mode with no public access."
  }
}

run "every_model_api_has_a_policy_that_runs_the_gateway_policy" {
  command = plan

  assert {
    condition     = length(azurerm_api_management_api_policy.model) == length(azurerm_api_management_api.model) && alltrue([for p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "<base />")])
    error_message = "Each model API has its own policy, and each begins with the gateway policy."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "<otherwise>")])
    error_message = "A caller class with no branch for the API is refused."
  }
}

run "the_gateway_validates_tokens_and_counts_per_principal" {
  command = plan

  assert {
    condition     = strcontains(azurerm_api_management_policy.gateway.xml_content, "validate-azure-ad-token") && strcontains(azurerm_api_management_policy.gateway.xml_content, "https://login.microsoftonline.us")
    error_message = "The gateway validates each caller's Entra token against the Azure Government sign-in endpoint."
  }
  assert {
    condition     = !strcontains(azurerm_api_management_policy.gateway.xml_content, "context.Request.IpAddress") && !strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "IpAddress")
    error_message = "No limit counts by source address."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "llm-token-limit") && strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "quota-by-key") && !strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "llm-token-limit")
    error_message = "Generative APIs count tokens, and detection counts calls."
  }
}

run "the_block_list_is_the_registers" {
  command = plan

  assert {
    condition     = azurerm_api_management_named_value.blocked.value == "none"
    error_message = "The named value carries the register's block list, which is empty."
  }
  assert {
    condition     = strcontains(azurerm_api_management_policy.gateway.xml_content, "{{blocked-callers}}")
    error_message = "The gateway policy refuses a blocked caller."
  }
}

run "an_unregistered_application_id_is_refused" {
  command = plan

  variables {
    caller_app_ids = {
      llm-assistant    = "00000000-0000-0000-0000-00000000a101"
      report-index     = "00000000-0000-0000-0000-00000000a102"
      planning-agent   = "00000000-0000-0000-0000-00000000a103"
      coding-agent     = "00000000-0000-0000-0000-00000000a104"
      alert-triage     = "00000000-0000-0000-0000-00000000a105"
      analyst-portal   = "00000000-0000-0000-0000-00000000a106"
      detection-ingest = "00000000-0000-0000-0000-00000000a107"
      stranger         = "00000000-0000-0000-0000-00000000a199"
    }
  }

  expect_failures = [azurerm_api_management.gateway]
}

run "logs_carry_the_caller_and_never_a_body" {
  command = plan

  assert {
    condition     = azurerm_api_management_diagnostic.azure_monitor.sampling_percentage == 100 && azurerm_api_management_diagnostic.azure_monitor.backend_request[0].body_bytes == 0 && contains(azurerm_api_management_diagnostic.azure_monitor.backend_request[0].headers_to_log, "X-Kestrel-Caller")
    error_message = "Every call is logged with its principal, and no prompt body is logged."
  }
}

run "every_model_and_use_case_has_a_kill_switch_created_off" {
  command = plan

  assert {
    condition     = length(azurerm_api_management_named_value.switch) == 10 && alltrue([for s in azurerm_api_management_named_value.switch : s.value == "off"])
    error_message = "Each of the three model APIs and seven admitted principals has a kill switch, created off."
  }
  assert {
    condition     = toset(keys(azurerm_api_management_named_value.containment)) == toset(["contain-planning-agent", "contain-coding-agent"]) && alltrue([for c in azurerm_api_management_named_value.containment : c.value == "none"])
    error_message = "Each agent has a containment level, created at none."
  }
}

run "a_switched_off_model_answers_with_its_safe_mode" {
  command = plan

  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "{{kill-${k}}}") && strcontains(p.xml_content, "{{kill-planning-agent}}") && strcontains(p.xml_content, "set-status code=\"503\"") && strcontains(p.xml_content, "X-Kestrel-Safe-Mode")])
    error_message = "Every model API reads its own switch and each use case's, and answers a switched-off call with 503 and the safe mode header."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "ai-faults-${k}") && strcontains(p.xml_content, "&gt;= 20")])
    error_message = "Each API trips into safe mode on its own after twenty backend faults."
  }
}

run "a_contained_agent_is_slowed_held_to_drafting_or_refused" {
  command = plan

  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "{{contain-coding-agent}}") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "read-only") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "[&quot;tools&quot;]") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "suspended")
    error_message = "The chat API reads each agent's containment level, refuses tool calls at read-only, and refuses everything when suspended."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "rate-limit-by-key calls=\"10\"")
    error_message = "A rate-limited agent gets ten calls a minute."
  }
}

run "every_api_validates_its_input_before_its_limits" {
  command = plan

  assert {
    condition     = length(azurerm_api_management_global_schema.input) == length(azurerm_api_management_api.model) && alltrue([for k, s in azurerm_api_management_global_schema.input : s.type == "json" && s.schema_id == "${k}-input"])
    error_message = "Each model API publishes its own JSON input schema (AI-8.5.1)."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "schema-id=\"${k}-input\"") && strcontains(p.xml_content, "unspecified-content-type-action=\"prevent\"") && strcontains(p.xml_content, "size-exceeded-action=\"prevent\"")])
    error_message = "Each API refuses a request that fails its schema, its size, or its content type."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "Compressed request bodies are refused") && strcontains(p.xml_content, "nesting deeper than")])
    error_message = "Each API refuses compressed bodies and deep nesting (AI-8.5.2)."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "invisible format characters") && !strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "invisible format characters")
    error_message = "Generative APIs check text length and hidden characters, and the image API does not scan its encoding."
  }
  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : length(split("validate-content", p.xml_content)[0]) < length(split("rate-limit-by-key", p.xml_content)[0])])
    error_message = "A malformed request is refused before it draws on any limit."
  }
}

run "the_detection_api_responds_to_extraction_on_its_own" {
  command = plan

  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "extraction-suspended") && strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "renewal-period=\"0\"")
    error_message = "The detection API suspends an extracting principal and counts its calls for the version's life (AI-8.1.2)."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "name=\"X-Kestrel-Boundary\" exists-action=\"delete\"") && strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "name=\"X-Kestrel-Detail\" exists-action=\"override\"")
    error_message = "The gateway sets the response detail itself and never returns the boundary mark."
  }
  assert {
    condition     = !strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "ai-xcalls-")
    error_message = "Extraction scoring applies only to models KESTREL owns."
  }
}

run "generative_responses_pass_the_output_guard_and_fail_closed" {
  command = plan

  assert {
    condition     = alltrue([for k in ["ai-foundation-chat", "ai-embedding"] : strcontains(azurerm_api_management_api_policy.model[k].xml_content, "/v1/output") && strcontains(azurerm_api_management_api_policy.model[k].xml_content, "guard-unavailable")])
    error_message = "Each generative API sends its responses to the output guard, and withholds when the guard does not answer (AI-8.6.1 and AI-8.6.2)."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "set-status code=\"502\" reason=\"Output withheld\"") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "output_withheld")
    error_message = "A withheld chat response is replaced by the API's safe default."
  }
  assert {
    condition     = !strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "/v1/output")
    error_message = "The detection API's outputs are checked by its transformer, not the guard."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "Personal information screening is unavailable") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "llm-assistant,planning-agent,coding-agent")
    error_message = "The chat API screens the principals whose inputs carry typed text, and refuses when the screen does not answer (AI-8.8.1)."
  }
}

run "every_response_carries_its_ai_participation_mark" {
  command = plan

  assert {
    condition     = alltrue([for k, p in azurerm_api_management_api_policy.model : strcontains(p.xml_content, "X-Kestrel-AI-Participation")])
    error_message = "Every model API marks its responses with the model, version, and role (AI-8.6.3)."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "model=gpt-4o; version=") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "2024-11-20") && strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "GetValueOrDefault(&quot;X-Kestrel-Model-Version&quot;")
    error_message = "A hosted model's mark names its pinned version, and a first-party model's comes from its transformer's version header."
  }
}

run "the_chat_api_names_its_content_filter_and_screens_each_request" {
  command = plan

  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "name=\"x-policy-id\" exists-action=\"override\"") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "{ \"llm-assistant\", \"kestrel-isr\" }") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "{ \"alert-triage\", \"kestrel-standard\" }")
    error_message = "The gateway names each chat principal's provider configuration, and only the ISR callers get the modified one (AI-8.9.1)."
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "/v1/filter") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "Content filtering is unavailable") && strcontains(azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content, "set-status code=\"422\"")
    error_message = "Each chat request passes the content filter, which refuses a block and fails closed."
  }
  assert {
    condition     = length(split("/v1/filter", azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content)[0]) < length(split("/v1/redact", azurerm_api_management_api_policy.model["ai-foundation-chat"].xml_content)[0])
    error_message = "The content filter runs before personal information screening, which stays the last inbound step."
  }
  assert {
    condition     = !strcontains(azurerm_api_management_api_policy.model["ai-embedding"].xml_content, "x-policy-id") && !strcontains(azurerm_api_management_api_policy.model["ai-detection-inference"].xml_content, "/v1/filter")
    error_message = "Only the chat API carries the content filter."
  }
}
