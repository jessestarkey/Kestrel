# The ground segment firewalls' conduit rules, applied through the IT/OT DMZ's Panorama.
# NE-1.6.3, under CMP Section 8.
#
# Everything here comes from ../ot-zones.yaml, which check_ot_zones.py tests. One device
# group serves every operating site, since each site has the same zones. A rule names an
# address only on the DMZ side, where it reaches one DMZ component, and the zones bound
# the rest. The pipeline applies this root to the DMZ's Panorama over F35, so firewall
# management never crosses from IT into OT. The API key reaches the provider from the
# pipeline, never from this repository.

provider "panos" {
  hostname = var.panorama_hostname
}

locals {
  m     = yamldecode(file("${path.module}/../ot-zones.yaml"))
  rb    = yamldecode(file("${path.module}/../rulebase.yaml"))
  group = "kestrel-ground-segment"
  where = { device_group = { name = local.group } }

  # Each site's zones, at the zone's octet in the site's range, and each DMZ component.
  site_addresses = merge([for s in local.m.sites : { for z, v in local.m.zones : "${s.id}-${z}" => cidrsubnet(s.range, 4, v.octet) }]...)
  dmz_addresses  = { for c in local.m.dmz.components : c.id => c.range }

  # One rule per conduit rule, in the model's order. A reserved conduit is built disabled.
  conduit_rules = flatten([for c in local.m.conduits : [for r in c.rules : {
    name     = r.name
    conduit  = c.id
    from     = try(tolist(r.from), [r.from])
    to       = try(tolist(r.to), [r.to])
    apps     = r.applications
    services = try(r.services, ["application-default"])
    flows    = try(r.flows, [])
    disabled = !try(c.active, true)
    dmz      = try(r.dmz_component, null)
  }]])

  # The relays that take the firewalls' logs over F22, two hosts in their range.
  relay_range = [for c in local.m.dmz.components : c.range if c.id == "it-ot-dmz-relays"][0]
  relays      = [cidrhost(local.relay_range, 4), cidrhost(local.relay_range, 5)]
  syslog_port = 6514
  log_types   = ["traffic", "threat", "url", "data", "auth"]
}

resource "panos_device_group" "ground_segment" {
  location    = { panorama = {} }
  name        = local.group
  description = "Every operating site's ground segment firewall"
}

resource "panos_addresses" "ground_segment" {
  location   = local.where
  addresses  = { for k, v in merge(local.site_addresses, local.dmz_addresses) : k => { ip_netmask = v } }
  depends_on = [panos_device_group.ground_segment]
}

# The log-forwarding service the C5 log rule names, shared with the hubs' rule base.
resource "panos_service" "syslog_tls" {
  location   = local.where
  name       = "kestrel-syslog-tls"
  protocol   = { (local.rb.services["kestrel-syslog-tls"].protocol) = { destination_port = tostring(local.rb.services["kestrel-syslog-tls"].port) } }
  depends_on = [panos_device_group.ground_segment]
}

resource "panos_template" "ground_segment" {
  location    = { panorama = {} }
  name        = local.group
  description = "Device settings for every ground segment firewall, including their log destinations"
}

# Every firewall's logs go to the DMZ's relays over TLS, which forward them to Splunk.
resource "panos_syslog_profile" "relays" {
  location = { template = { name = panos_template.ground_segment.name } }
  name     = "kestrel-dmz-relays"
  servers = [for i, h in local.relays : {
    name      = "dmz-relay-${i + 1}"
    server    = h
    port      = local.syslog_port
    transport = "SSL"
    format    = "BSD"
    facility  = "LOG_USER"
  }]
}

resource "panos_log_forwarding_profile" "relays" {
  location    = local.where
  name        = "kestrel-dmz-relays"
  description = "Every log type to the DMZ relays and to Panorama"
  match_list = [for t in local.log_types : {
    name             = "${t}-to-relays"
    log_type         = t
    filter           = "All Logs"
    send_syslog      = [panos_syslog_profile.relays.name]
    send_to_panorama = true
  }]
  depends_on = [panos_device_group.ground_segment]
}

resource "panos_security_policy" "conduits" {
  location = { device_group = { name = local.group, rulebase = "pre-rulebase" } }
  rules = concat([for r in local.conduit_rules : {
    name                  = r.name
    description           = "Conduit ${r.conduit}${length(r.flows) > 0 ? ", carries ${join(", ", r.flows)}" : ""}"
    source_zones          = r.from
    destination_zones     = r.to
    source_addresses      = contains(r.from, "it-ot-dmz") ? [r.dmz] : ["any"]
    destination_addresses = contains(r.to, "it-ot-dmz") ? [r.dmz] : ["any"]
    applications          = r.apps
    services              = r.services
    category              = ["any"]
    action                = "allow"
    disabled              = r.disabled
    log_end               = true
    log_setting           = panos_log_forwarding_profile.relays.name
    }], [{
    name                  = "deny-everything-else"
    description           = "Deny"
    source_zones          = ["any"]
    destination_zones     = ["any"]
    source_addresses      = ["any"]
    destination_addresses = ["any"]
    applications          = ["any"]
    services              = ["any"]
    category              = ["any"]
    action                = "deny"
    disabled              = false
    log_end               = true
    log_setting           = panos_log_forwarding_profile.relays.name
  }])
  depends_on = [panos_addresses.ground_segment, panos_service.syslog_tls]
}
