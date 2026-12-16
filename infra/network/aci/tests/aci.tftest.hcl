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
    condition     = length(aci_application_epg.segment) == 12 && alltrue([for k, b in aci_bridge_domain.segment : contains(keys(aci_application_epg.segment), k)])
    error_message = "Each of the data center's twelve segments has its own endpoint group and bridge domain."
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
