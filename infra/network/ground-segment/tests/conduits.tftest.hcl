# Tests that the ground segment root builds the conduit rules as ot-zones.yaml declares
# them, against a mock provider. Run from infra/network/ground-segment: tofu test

mock_provider "panos" {}

variables {
  state_passphrase = "test-only-passphrase"
}

run "rules_follow_the_model_and_end_in_a_deny" {
  command = plan

  assert {
    condition = [for r in panos_security_policy.conduits.rules : r.name] == concat(flatten([for c in local.m.conduits : [for r in c.rules : concat(
      [for n in ["", "-spare", "-maintenance", "-tuning", "-unapproved", "-fallback"] : "${r.name}${n}" if r.name == "c2-launch-control" && (n != "-tuning" || length(local.detect) > 0)],
    [for n in [r.name] : n if n != "c2-launch-control"])]]), ["deny-control-system-to-dmz", "deny-everything-else"])
    error_message = "One rule per conduit rule, in the model's order, with C2 expanded for command inspection and a tuning rule only while a command is under tuning, then the two denies."
  }
  assert {
    condition     = panos_security_policy.conduits.rules[length(local.rules) + 1].action == "deny" && panos_security_policy.conduits.rules[length(local.rules) + 1].applications == toset(["any"])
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
    contains(r.destination_zones, "it-ot-dmz") ? length(r.destination_addresses) == 1 && contains(keys(local.dmz_addresses), tolist(r.destination_addresses)[0]) : true) if r.action == "allow"])
    error_message = "An allow rule reaching the DMZ names the one component it reaches."
  }
  assert {
    condition     = alltrue([for r in panos_security_policy.conduits.rules : length(setintersection(toset(r.applications), toset(keys(local.m.applications.control_system)))) == 0 if r.action == "allow" && contains(setunion(r.source_zones, r.destination_zones), "it-ot-dmz")])
    error_message = "No allow rule carries a control system application to the DMZ."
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

# NE-2.11.1 to NE-2.11.3. The C2 rules allow each role only its approved commands.
run "launch_control_allows_only_approved_commands" {
  command = plan

  assert {
    condition     = length(panos_application.launch_control) == length(local.cmd.commands) + 1 && alltrue([for k, a in panos_application.launch_control : k == local.proto.parent ? a.parent_app == null : a.parent_app == local.proto.parent])
    error_message = "One custom application for the protocol and one for each command, each command a child of the protocol."
  }
  assert {
    condition     = panos_application.launch_control["klc-arm"].signature[0].and_condition[0].or_condition[0].operator.pattern_match.pattern == "KLRC\\x01 00 20\\x"
    error_message = "A command is matched on the header, the version, and its opcode."
  }
  assert {
    condition = alltrue([for r in panos_security_policy.conduits.rules : (
      length(setintersection(r.applications, toset([for c in local.cmd.commands : c.app if contains(["maintenance", "prohibited"], c.class)]))) == 0
    ) if r.action == "allow" && r.name != "c2-launch-control-maintenance"])
    error_message = "No allow rule but the maintenance rule carries a maintenance command, and none carries a prohibited one."
  }
  assert {
    condition     = one([for r in panos_security_policy.conduits.rules : r.applications if r.name == "c2-launch-control-spare"]) == toset(concat([local.proto.parent], [for c in local.cmd.commands : c.app if c.class == "status" && c.mode == "block"]))
    error_message = "A spare station sends only status reads."
  }
  assert {
    condition     = one([for r in panos_security_policy.conduits.rules : r.schedule if r.name == "c2-launch-control-maintenance"]) == "maintenance-window" && one([for r in panos_security_policy.conduits.rules : r.schedule if r.name == "c5-brokered-maintenance"]) == "maintenance-window"
    error_message = "Maintenance commands and brokered maintenance run only in the maintenance window."
  }
  assert {
    condition     = one([for r in panos_security_policy.conduits.rules : r.action == "deny" && r.applications == toset(local.cmd_apps) if r.name == "c2-launch-control-unapproved"])
    error_message = "Every command the allow rules did not admit is denied by name."
  }
  assert {
    condition = one([for r in panos_security_policy.conduits.rules : r.applications == toset(["unknown-tcp"]) && r.services == toset(["kestrel-launch-control-tcp"]) && r.source_addresses == toset(["os1-stations-operational", "os2-stations-operational"])
    if r.name == "c2-launch-control-fallback"])
    error_message = "The fallback admits only unidentified traffic, from operational stations, on the launcher's port."
  }
  assert {
    condition     = panos_addresses.station_roles.addresses["os1-stations-operational"].ip_netmask == "10.40.2.8/29" && panos_addresses.station_roles.addresses["os2-stations-spare"].ip_netmask == "10.40.18.16/29"
    error_message = "A role's block is its /29 within the site's stations zone."
  }
  assert {
    condition     = one([for r in panos_security_policy.conduits.rules : r.action == "deny" && contains(r.destination_zones, "it-ot-dmz") && contains(r.applications, "klc-launch") && contains(r.applications, "kestrel-uas-command") if r.name == "deny-control-system-to-dmz"])
    error_message = "Control system applications toward the DMZ are denied by name."
  }
}
