# Tests for the data center's fabric policy, against a mock provider so they need no
# APIC. Run from infra/network/aci: tofu test

mock_provider "aci" {}

variables {
  apic_private_key = "/dev/null"
  state_passphrase = "test-only-passphrase"
}

run "every_segment_is_its_own_endpoint_group_in_an_enforced_vrf" {
  command = plan

  assert {
    condition     = aci_vrf.mission.policy_control_enforcement_mode == "enforced"
    error_message = "The VRF enforces policy, so only contracts join endpoint groups."
  }
  assert {
    condition     = length(aci_application_epg.segment) == 13 && alltrue([for k, b in aci_bridge_domain.segment : contains(keys(aci_application_epg.segment), k)])
    error_message = "Each of the data center's thirteen segments has its own endpoint group and bridge domain."
  }
}

run "no_contract_crosses_the_vendor_split" {
  command = plan

  assert {
    condition = alltrue([
      for k, b in aci_epg_to_contract.binding : !(strcontains(k, "mt1") && strcontains(k, "mt2"))
    ])
    error_message = "No contract joins Mission Team 1's zone to Mission Team 2's."
  }
  assert {
    condition     = length([for k, b in aci_epg_to_contract.binding : k if startswith(k, "mt1-training-release/") && b.contract_type == "consumer"]) == 1
    error_message = "Only the ML training zone consumes Mission Team 1's released data."
  }
}

run "the_firewall_reaches_every_segment_through_one_external_group" {
  command = plan

  assert {
    condition     = length(aci_epg_to_contract.hub_firewall) == length(aci_application_epg.segment)
    error_message = "Every segment reaches the hub firewall, and only through the one contract."
  }
  assert {
    condition     = aci_l3_ext_subnet.everything.ip == "0.0.0.0/0"
    error_message = "The external group stands for everything beyond the firewall."
  }
}

run "administrators_use_the_directory_with_lockout_and_timeout" {
  command = plan

  assert {
    condition     = length(aci_ldap_provider.directory) >= 2 && alltrue([for p in aci_ldap_provider.directory : p.enable_ssl == "yes" && p.port == "636" && p.ssl_validation_level == "strict"])
    error_message = "The APIC authenticates administrators against at least two domain controllers over verified LDAPS."
  }
  assert {
    condition     = aci_default_authentication.directory.realm == "ldap" && aci_console_authentication.local.realm == "local"
    error_message = "Sign-in uses the directory, and the local account of last resort works only at the console."
  }
  assert {
    condition     = tonumber(aci_global_security.kestrel.ui_idle_timeout_seconds) <= 600 && tonumber(aci_global_security.kestrel.max_failed_attempts) <= 3 && aci_global_security.kestrel.enable_login_block == "enable"
    error_message = "Idle sessions end within 10 minutes, and three failures block the account."
  }
}

run "no_bridge_domain_carries_ipv6" {
  command = plan

  assert {
    condition     = alltrue([for s in aci_subnet.gateway : !strcontains(s.ip, ":")])
    error_message = "Every data center segment is IPv4 only (NE-1.2.3), so no gateway may carry an IPv6 address."
  }
}

# RC-1.3.1. The fabric exports its configuration every night to the backup server's
# remote location, without secure fields, so the 24h Veeam file job has a fresh copy.
run "the_fabric_exports_its_configuration_nightly" {
  command = plan

  assert {
    condition     = aci_recurring_window.config_export.day == "every-day" && aci_configuration_export_policy.nightly.format == "json"
    error_message = "The configuration export runs every day, as JSON."
  }
  assert {
    condition     = aci_configuration_export_policy.nightly.include_secure_fields == "no" && aci_configuration_export_policy.nightly.snapshot == "no"
    error_message = "The export leaves secure fields out and goes to the remote location, not a local snapshot."
  }
  assert {
    condition     = aci_configuration_export_policy.nightly.relation_config_rs_remote_path == "uni/fabric/path-kestrel-backup-exports"
    error_message = "The export writes to the backup server's remote location."
  }
}

run "access_ports_shut_down_on_a_storm" {
  command = plan

  assert {
    condition     = aci_rest_managed.storm_control.class_name == "stormctrlIfPol" && aci_rest_managed.storm_control.content.stormCtrlAction == "shutdown"
    error_message = "Storm control shuts a flooding port down (NE-2.5.4)."
  }
  assert {
    condition     = tonumber(aci_rest_managed.storm_control.content.bcRate) <= 5 && tonumber(aci_rest_managed.storm_control.content.mcRate) <= 5 && tonumber(aci_rest_managed.storm_control.content.uucRate) <= 10
    error_message = "Each storm limit is a small share of the port's bandwidth."
  }
}

run "quarantine_keeps_only_telemetry_and_the_firewall" {
  command = plan

  assert {
    condition     = length(aci_application_epg.quarantine) > 0 && alltrue([for k, e in aci_application_epg.quarantine : e.useg_epg == "yes" && e.intra_epg_isolation == "enforced"])
    error_message = "Each quarantine group is microsegmented, and its hosts cannot reach each other."
  }
  assert {
    condition     = !contains(keys(aci_application_epg.quarantine), "dc-tier0") && !contains(keys(aci_application_epg.quarantine), "it-ot-dmz") && !contains(keys(aci_application_epg.quarantine), "dc-oob-management")
    error_message = "Tier 0, the IT/OT DMZ, and the management network have no quarantine group."
  }
  assert {
    condition     = alltrue([for b in aci_epg_to_contract.quarantine : b.contract_type == "consumer" && b.contract_dn == aci_contract.flow["security-logging"].id])
    error_message = "A quarantine group consumes only the security logging contract inside the fabric."
  }
  assert {
    condition     = alltrue([for k, e in aci_application_epg.quarantine : e.relation_to_bridge_domain.bridge_domain_name == aci_bridge_domain.segment[k].name])
    error_message = "Each quarantine group sits on its own segment's bridge domain."
  }
}
