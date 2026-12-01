# Tests that the Panorama root builds the rule base exactly as rulebase.yaml declares
# it, against a mock provider. Run from infra/network/panorama: tofu test

mock_provider "panos" {}

variables {
  state_passphrase = "test-only-passphrase"
}

run "rules_follow_the_file_in_order" {
  command = plan

  assert {
    condition     = [for r in panos_security_policy.shared.rules : r.name] == [for r in local.rb.rules : r.name]
    error_message = "The rules must be built in the file's order."
  }
  assert {
    condition     = panos_security_policy.shared.rules[length(local.rb.rules) - 1].action == "deny"
    error_message = "The last rule must deny."
  }
}

run "every_allow_carries_the_strict_profiles_and_logs" {
  command = plan

  assert {
    condition     = alltrue([for r in panos_security_policy.shared.rules : r.log_end == true])
    error_message = "Every rule logs at session end."
  }
  assert {
    condition     = alltrue([for r in panos_security_policy.shared.rules : r.action != "allow" || r.profile_setting.group == tolist(["kestrel-strict"])])
    error_message = "Every allow rule carries the strict security profile group."
  }
}

run "known_bad_categories_are_blocked" {
  command = plan

  assert {
    condition     = contains(panos_url_filtering_security_profile.kestrel.block, "command-and-control") && contains(panos_url_filtering_security_profile.kestrel.block, "malware")
    error_message = "Malware and command-and-control categories must be blocked."
  }
}
