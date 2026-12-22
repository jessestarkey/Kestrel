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
    condition     = alltrue([for r in panos_security_policy.shared.rules : r.action != "allow" || contains(["kestrel-strict", "kestrel-east-west-alert"], r.profile_setting.group[0])])
    error_message = "Every allow rule carries one of the intrusion prevention profile groups."
  }
}

run "intrusion_prevention_blocks_at_the_edge_and_the_circuits" {
  command = plan

  assert {
    condition = alltrue([for r in panos_security_policy.shared.rules : r.profile_setting.group == tolist(["kestrel-strict"])
    if contains(["inbound-to-the-edge", "f7-edge-to-mission-prod", "f42-key-import", "f8-mt1-to-data-lake", "f30-mirror-to-package-sources"], r.name)])
    error_message = "Inbound, circuit, and outbound rules carry the blocking profile group."
  }
  assert {
    condition = alltrue([for r in panos_security_policy.shared.rules : r.profile_setting.group == tolist([local.tp.rule_sets[local.tp.modes["east-west"].mode].group])
    if contains(["f25-devtest-to-shared-services", "f9-f16-mission-to-models", "f24-runners-to-devtest"], r.name)])
    error_message = "Rules between spokes carry the group the east-west mode names."
  }
  assert {
    condition     = alltrue([for r in panos_vulnerability_security_profile.kestrel["block"].rules : r.action.reset_both != null if contains(r.severity, "critical")])
    error_message = "The blocking rule set resets critical matches."
  }
  assert {
    condition     = alltrue([for r in panos_anti_spyware_security_profile.kestrel["alert"].rules : r.action.alert != null if contains(r.severity, "critical")])
    error_message = "The alert rule set only logs critical matches."
  }
  assert {
    condition     = panos_security_profile_group.kestrel["block"].vulnerability == tolist(["kestrel-vulnerability-block"]) && panos_security_profile_group.kestrel["block"].spyware == tolist(["kestrel-spyware-block"])
    error_message = "The blocking group carries the blocking rule sets."
  }
}

run "content_updates_install_after_the_threshold" {
  command = plan

  assert {
    condition     = panos_dynamic_updates.content.update_schedule.threats.recurring.hourly.action == "download-and-install" && panos_dynamic_updates.content.update_schedule.threats.recurring.threshold >= 6
    error_message = "Threat content installs on a schedule, after at least a six hour threshold."
  }
}

run "administrators_use_the_directory_with_lockout" {
  command = plan

  assert {
    condition     = panos_ldap_profile.directory.ssl && panos_ldap_profile.directory.verify_server_certificate && length(panos_ldap_profile.directory.servers) >= 2 && alltrue([for s in panos_ldap_profile.directory.servers : s.port == 636])
    error_message = "Administrators authenticate against at least two domain controllers over verified LDAPS."
  }
  assert {
    condition     = panos_authentication_profile.administrators.lockout.failed_attempts <= 3 && panos_authentication_profile.administrators.lockout.lockout_time >= 15
    error_message = "Three failed sign-ins lock an administrator out for at least 15 minutes."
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
    condition     = panos_service.kestrel["kestrel-syslog-tls"].protocol.tcp.destination_port == "6514-6519"
    error_message = "The syslog over TLS service must cover every Splunk listener."
  }
}

# NE-2.4.8. Workload mutual TLS is exempt first, every outbound ssl rule is decrypted or
# exempt, and the profile refuses servers KESTREL could not trust directly.
run "outbound_tls_is_decrypted_with_named_exemptions" {
  command = plan

  assert {
    condition     = panos_decryption_policy.outbound.rules[0].name == "no-decrypt-workload-mtls" && panos_decryption_policy.outbound.rules[0].action == "no-decrypt"
    error_message = "The workload mutual TLS exemption comes before any rule that decrypts."
  }
  assert {
    condition     = alltrue([for r in panos_decryption_policy.outbound.rules : r.action == "no-decrypt" || (r.profile == "kestrel-forward-proxy" && contains(r.destination_zones, "outside"))])
    error_message = "Every decrypting rule uses the forward proxy profile and only reaches outside."
  }
  assert {
    condition     = length([for r in panos_decryption_policy.outbound.rules : r if r.action == "decrypt"]) == length(local.rb.decryption.decrypt)
    error_message = "Each listed rule is decrypted, and nothing else."
  }
  assert {
    condition     = contains([for r in panos_decryption_policy.outbound.rules : r.name], "decrypt-f30-mirror-to-package-sources") && contains([for r in panos_decryption_policy.outbound.rules : r.name], "no-decrypt-f29-m365-dod")
    error_message = "Package pulls are decrypted, and Microsoft 365 is exempt."
  }
  assert {
    condition     = alltrue([for r in panos_decryption_policy.outbound.rules : r.log_fail && r.log_success])
    error_message = "Every decryption rule logs its handshakes."
  }
  assert {
    condition     = panos_decryption_profile.forward_proxy.ssl_forward_proxy.block_expired_certificate && panos_decryption_profile.forward_proxy.ssl_forward_proxy.block_untrusted_issuer && panos_decryption_profile.forward_proxy.ssl_protocol_settings.min_version == "tls1-2"
    error_message = "The profile refuses expired and untrusted servers, and TLS before 1.2."
  }
  assert {
    condition     = !panos_decryption_profile.forward_proxy.ssl_protocol_settings.enc_algo_3des && !panos_decryption_profile.forward_proxy.ssl_protocol_settings.enc_algo_rc4 && !panos_decryption_profile.forward_proxy.ssl_protocol_settings.auth_algo_sha1
    error_message = "The profile allows no 3DES, RC4, or SHA-1."
  }
}

run "signatures_are_narrowed_only_by_the_tuning_register" {
  command = plan

  assert {
    condition = alltrue([for k, v in panos_vulnerability_security_profile.kestrel :
    length(coalesce(v.threat_exception, [])) == length([for n in try(local.tp.tuning.narrowings, []) : n if n.profile == "vulnerability" && n.rule_set == k])])
    error_message = "Each vulnerability profile carries exactly the narrowings the tuning register names for it (NE-3.2.5)."
  }

  assert {
    condition = alltrue([for k, v in panos_anti_spyware_security_profile.kestrel :
    length(coalesce(v.threat_exception, [])) == length([for n in try(local.tp.tuning.narrowings, []) : n if n.profile == "spyware" && n.rule_set == k])])
    error_message = "Each anti-spyware profile carries exactly the narrowings the tuning register names for it (NE-3.2.5)."
  }
}

run "every_zone_has_flood_and_spoofing_protection" {
  command = plan

  assert {
    condition     = toset(keys(panos_zone_protection_profile.zone)) == toset(flatten([for k, v in local.rb.zones : v]))
    error_message = "Every zone the rule base names has its own zone protection profile (NE-2.5.4)."
  }
  assert {
    condition     = alltrue([for z in values(panos_zone_protection_profile.zone) : z.discard_ip_spoof == true && z.flood.tcp_syn.enable && z.flood.udp.enable && z.flood.icmp.enable && z.flood.other_ip.enable])
    error_message = "Every profile discards spoofed sources and limits every flood type."
  }
  assert {
    condition     = alltrue([for z in values(panos_zone_protection_profile.zone) : z.flood.udp.red.alarm_rate < z.flood.udp.red.activate_rate && z.flood.udp.red.activate_rate < z.flood.udp.red.maximal_rate])
    error_message = "Each threshold alarms before it throttles, and throttles before it drops."
  }
}

run "quarantine_is_a_dynamic_group_denied_before_every_allow" {
  command = plan

  assert {
    condition     = panos_address_group.dynamic["kestrel-quarantine"].dynamic.filter == "'kestrel-quarantine'"
    error_message = "The quarantine group takes its members from the quarantine tag."
  }
  assert {
    condition     = index([for r in panos_security_policy.shared.rules : r.name], "deny-from-quarantine") < index([for r in panos_security_policy.shared.rules : r.name], "f25-devtest-to-shared-services")
    error_message = "The quarantine denies come before the first ordinary allow rule."
  }
}
