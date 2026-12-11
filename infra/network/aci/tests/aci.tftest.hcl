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
