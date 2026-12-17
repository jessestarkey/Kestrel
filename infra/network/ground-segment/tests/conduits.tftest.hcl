# Tests that the ground segment root builds the conduit rules as ot-zones.yaml declares
# them, against a mock provider. Run from infra/network/ground-segment: tofu test

mock_provider "panos" {}

variables {
  state_passphrase = "test-only-passphrase"
}

run "rules_follow_the_model_and_end_in_a_deny" {
  command = plan

  assert {
    condition     = [for r in panos_security_policy.conduits.rules : r.name] == concat(flatten([for c in local.m.conduits : [for r in c.rules : r.name]]), ["deny-everything-else"])
    error_message = "One rule per conduit rule, in the model's order, then the deny."
  }
  assert {
    condition     = panos_security_policy.conduits.rules[length(local.conduit_rules)].action == "deny" && panos_security_policy.conduits.rules[length(local.conduit_rules)].applications == toset(["any"])
    error_message = "The last rule denies everything else."
  }
  assert {
    condition     = alltrue([for r in panos_security_policy.conduits.rules : r.log_end == true && r.log_setting == "kestrel-dmz-relays"])
    error_message = "Every rule logs at session end to the DMZ relays."
  }
}

run "the_dmz_side_names_one_component" {
  command = plan

  assert {
    condition = alltrue([for r in panos_security_policy.conduits.rules : (
      contains(r.source_zones, "it-ot-dmz") ? length(r.source_addresses) == 1 && contains(keys(local.dmz_addresses), tolist(r.source_addresses)[0]) : true) && (
    contains(r.destination_zones, "it-ot-dmz") ? length(r.destination_addresses) == 1 && contains(keys(local.dmz_addresses), tolist(r.destination_addresses)[0]) : true)])
    error_message = "A rule reaching the DMZ names the one component it reaches."
  }
  assert {
    condition     = alltrue([for r in panos_security_policy.conduits.rules : length(setintersection(toset(r.applications), toset(keys(local.m.applications.control_system)))) == 0 if contains(setunion(r.source_zones, r.destination_zones), "it-ot-dmz")])
    error_message = "No control system application rides a conduit to the DMZ."
  }
}

run "reserved_conduits_are_disabled" {
  command = plan

  assert {
    condition     = alltrue([for r in panos_security_policy.conduits.rules : r.disabled == true if contains(setunion(r.source_zones, r.destination_zones), "payload-workstation")])
    error_message = "Every rule to the reserved workstation zone is built disabled."
  }
  assert {
    condition     = alltrue([for r in panos_security_policy.conduits.rules : r.disabled == false if !contains(setunion(r.source_zones, r.destination_zones), "payload-workstation")])
    error_message = "Every other rule is enabled."
  }
}

run "addresses_cover_each_site_and_the_dmz" {
  command = plan

  assert {
    condition     = length(panos_addresses.ground_segment.addresses) == length(local.m.sites) * length(local.m.zones) + length(local.m.dmz.components)
    error_message = "Each site's zones and each DMZ component have an address."
  }
  assert {
    condition     = panos_addresses.ground_segment.addresses["os2-stations"].ip_netmask == "10.40.18.0/24"
    error_message = "A zone's address is the zone's octet within its site's range."
  }
  assert {
    condition     = panos_syslog_profile.relays.servers[0].transport == "SSL" && panos_syslog_profile.relays.servers[0].port == 6514
    error_message = "Logs reach the relays over TLS."
  }
}
