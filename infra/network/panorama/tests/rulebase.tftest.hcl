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

run "every_rule_and_change_reaches_splunk" {
  command = plan

  assert {
    condition     = alltrue([for r in panos_security_policy.shared.rules : r.log_setting == panos_log_forwarding_profile.splunk.name])
    error_message = "Every rule forwards its logs through the Splunk log forwarding profile."
  }
  assert {
    condition     = alltrue([for m in panos_log_forwarding_profile.splunk.match_list : m.send_syslog == tolist([panos_syslog_profile.splunk.name]) && m.send_to_panorama])
    error_message = "Every log type goes to Splunk and to Panorama."
  }
  assert {
    condition     = alltrue([for s in panos_syslog_profile.splunk.servers : s.transport == "SSL"]) && length(panos_syslog_profile.splunk.servers) == 2
    error_message = "Both heavy forwarders receive the logs over TLS."
  }
  assert {
    condition     = panos_config_log_settings.splunk.syslog_profiles == tolist([panos_syslog_profile.splunk.name])
    error_message = "Configuration changes, including rule changes, go to Splunk."
  }
}

run "every_firewall_shows_the_notice_and_consent_banner" {
  command = plan

  assert {
    condition     = startswith(panos_general_settings.banner.login_banner, "You are accessing a U.S. Government (USG) Information System")
    error_message = "The firewalls' administrative logon shows the DoD notice and consent banner."
  }
}

run "log_rules_name_splunk_ports_not_application_default" {
  command = plan

  assert {
    condition     = alltrue([for r in panos_security_policy.shared.rules : r.services != tolist(["application-default"]) if startswith(r.name, "f10-") || startswith(r.name, "f43-")])
    error_message = "The F10 and F43 log rules must name the Splunk ports, since App-ID sees syslog over TLS as ssl."
  }
  assert {
    condition     = panos_service.kestrel["kestrel-syslog-tls"].protocol.tcp.destination_port == "6514-6518"
    error_message = "The syslog over TLS service must cover every Splunk listener."
  }
}
