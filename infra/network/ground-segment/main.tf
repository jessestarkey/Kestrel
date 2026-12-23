# The ground segment firewalls' conduit rules, applied through the IT/OT DMZ's Panorama.
# NE-1.6.3, under CMP Section 8. The C2 rule carries the command inspection of
# ../ot-commands.yaml, NE-2.11.1 to NE-2.11.3.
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
    src      = []
    action   = "allow"
    schedule = try(r.schedule, null)
    dst      = []
  }]])

  # DI-4.9.1 and DI-4.9.2. Every rule touching an unpatchable asset's zone takes the
  # virtual patching group, from ../../vpmp/unpatchable.yaml.
  up       = yamldecode(file("${path.module}/../../vpmp/unpatchable.yaml"))
  vp       = local.up.virtual_patching
  up_zones = toset([for a in local.up.assets : a.zone])
  pinned   = distinct(flatten([for a in local.up.assets : [for f in a.flaws : [for t in f.threat_ids : tostring(t)]]]))
  tp       = yamldecode(file("${path.module}/../threat-prevention.yaml"))

  # The relays that take the firewalls' logs over F22, two hosts in their range.
  relay_range = [for c in local.m.dmz.components : c.range if c.id == "it-ot-dmz-relays"][0]
  relays      = [cidrhost(local.relay_range, 4), cidrhost(local.relay_range, 5)]
  syslog_port = 6514
  log_types   = ["traffic", "threat", "url", "data", "auth"]

  # NE-2.11.1 to NE-2.11.3. The launch and recovery command set, from ../ot-commands.yaml.
  # Each command is a child application of the protocol's parent, matched on its opcode.
  cmd      = yamldecode(file("${path.module}/../ot-commands.yaml"))
  proto    = local.cmd.protocol
  c2       = local.proto.conduit_rule
  cmd_apps = [for c in local.cmd.commands : c.app]
  patterns = merge({ (local.proto.parent) = local.proto.parent_pattern }, {
    for c in local.cmd.commands : c.app => format("KLRC\\x01 %s %s\\x", substr(c.opcode, 0, 2), substr(c.opcode, 2, 2))
  })
  # Each role's settled commands, its maintenance commands, and the commands under tuning.
  role_apps  = { for k, r in local.cmd.roles : k => [for c in local.cmd.commands : c.app if contains(r.allowed, c.class) && c.mode == "block"] }
  role_maint = { for k, r in local.cmd.roles : k => [for c in local.cmd.commands : c.app if contains(r.maintenance, c.class) && c.mode == "block"] }
  detect     = [for c in local.cmd.commands : c.app if c.mode == "detect"]
  # Each role's block of every site's stations zone.
  role_addresses = merge([for s in local.m.sites : {
    for k, r in local.cmd.roles : "${s.id}-stations-${k}" => cidrsubnet(cidrsubnet(s.range, 4, local.m.zones.stations.octet), 5, r.block)
  }]...)
  role_names = { for k, r in local.cmd.roles : k => [for s in local.m.sites : "${s.id}-stations-${k}"] }

  # The C2 rule from the model becomes one allow rule per role, the scheduled maintenance
  # rule, the tuning rule, the deny for every other command, and the fallback that admits
  # only unidentified traffic on the launcher's port when inspection fails.
  c2_base = one([for r in local.conduit_rules : r if r.name == local.c2])
  c2_rules = concat(
    [for k, apps in local.role_apps : merge(local.c2_base, {
      name = k == "operational" ? local.c2 : "${local.c2}-${k}", apps = concat([local.proto.parent], apps), src = local.role_names[k]
    })],
    [for k, apps in local.role_maint : merge(local.c2_base, {
      name = "${local.c2}-maintenance", apps = apps, src = local.role_names[k], schedule = local.cmd.maintenance_schedule
    }) if length(apps) > 0],
    [for x in [1] : merge(local.c2_base, { name = "${local.c2}-tuning", apps = local.detect }) if length(local.detect) > 0],
    [merge(local.c2_base, { name = "${local.c2}-unapproved", apps = local.cmd_apps, action = "deny" })],
    [merge(local.c2_base, {
      name = "${local.c2}-fallback", apps = ["unknown-tcp"], services = [local.proto.service], src = local.role_names["operational"]
    })]
  )
  base_rules = flatten([for r in local.conduit_rules : concat(
    [for x in local.c2_rules : x if r.name == local.c2],
    [for x in [r] : x if r.name != local.c2]
  )])

  # ID-4.5.5. An approved extension adds, for its site only, a copy of each rule on the
  # maintenance window's schedule, on the extension's schedule. The copy reaches only that
  # site's stations, so an extension at one site opens nothing at another.
  extension = "maintenance-extension"
  rules = flatten([for r in local.base_rules : concat([r], [for s in var.extended_sites : merge(r, {
    name     = "${r.name}-ext-${s}"
    schedule = local.extension
    src      = length(r.src) > 0 ? [for a in r.src : a if startswith(a, "${s}-")] : []
    dst      = contains(r.to, "it-ot-dmz") ? [] : [for z in r.to : "${s}-${z}"]
  }) if r.schedule == "maintenance-window"])])
}

resource "terraform_data" "extension_sites" {
  input = var.extended_sites
  lifecycle {
    precondition {
      condition     = alltrue([for s in var.extended_sites : contains([for x in local.m.sites : x.id], s)])
      error_message = "An extension names only an operating site the zone model holds."
    }
  }
}

# DI-4.9.2. The virtual patching rule set for unpatchable assets' conduits. It resets every
# match from low to critical, and pins each known flaw's threat IDs to reset both ends.
resource "panos_vulnerability_security_profile" "virtual_patch" {
  location    = local.where
  name        = local.vp.vulnerability
  description = "Virtual patching for unpatchable ground segment assets"
  rules = [for r in local.vp.rules : {
    name     = r.name
    severity = r.severity
    host     = "any"
    category = "any"
    action   = { (replace(r.action, "-", "_")) = {} }
  }]
  threat_exception = [for t in local.pinned : {
    name   = t
    action = { (replace(local.vp.pinned_action, "-", "_")) = {} }
  }]
  depends_on = [panos_device_group.ground_segment]
}

resource "panos_anti_spyware_security_profile" "virtual_patch" {
  location    = local.where
  name        = local.vp.spyware
  description = "Virtual patching for unpatchable ground segment assets"
  rules = [for r in local.vp.rules : {
    name     = r.name
    severity = r.severity
    category = "any"
    action   = { (replace(r.action, "-", "_")) = {} }
  }]
  depends_on = [panos_device_group.ground_segment]
}

resource "panos_security_profile_group" "virtual_patch" {
  location          = local.where
  name              = local.vp.group
  virus             = ["default"]
  spyware           = [panos_anti_spyware_security_profile.virtual_patch.name]
  vulnerability     = [panos_vulnerability_security_profile.virtual_patch.name]
  wildfire_analysis = ["default"]
}

# DI-4.9.2. Applications and threats content on every ground segment firewall, on the
# hubs' schedule and threshold, so a virtual patch takes each new signature.
resource "panos_dynamic_updates" "content" {
  location = { template = { name = panos_template.ground_segment.name } }
  update_schedule = {
    threats = {
      recurring = {
        hourly = {
          action = local.tp.content.action
          at     = local.tp.content.at_minute
        }
        threshold    = local.tp.content.threshold_hours
        sync_to_peer = local.tp.content.sync_to_peer
      }
    }
  }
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

# The maintenance window a scheduled rule names, from the zone model.
resource "panos_schedule" "ot" {
  for_each      = local.m.schedules
  location      = local.where
  name          = each.key
  schedule_type = { recurring = { weekly = each.value.weekly } }
  depends_on    = [panos_device_group.ground_segment]
}

# NE-2.11.1. Each station role's block of the stations zone, at every site.
resource "panos_addresses" "station_roles" {
  location   = local.where
  addresses  = { for k, v in local.role_addresses : k => { ip_netmask = v } }
  depends_on = [panos_device_group.ground_segment]
}

# NE-2.11.2. The launch and recovery protocol and each of its commands, as custom
# applications. A child is matched on its opcode in the session's request payload.
resource "panos_application" "launch_control" {
  for_each    = local.patterns
  location    = local.where
  name        = each.key
  description = each.key == local.proto.parent ? "Launch and recovery protocol session open and keepalive" : one([for c in local.cmd.commands : "${c.class}: ${c.does}" if c.app == each.key])
  category    = "business-systems"
  subcategory = "ics-protocols"
  technology  = "client-server"
  risk        = contains([for c in local.cmd.commands : c.app if contains(["maintenance", "prohibited"], c.class)], each.key) ? 5 : 3
  parent_app  = each.key == local.proto.parent ? null : local.proto.parent
  default     = { port = ["${local.proto.transport}/${local.proto.port}"] }
  signature = [{
    name       = "${each.key}-opcode"
    scope      = "transaction"
    order_free = false
    and_condition = [{
      name         = "header-and-opcode"
      or_condition = [{ name = "match", operator = { pattern_match = { context = local.proto.context, pattern = each.value } } }]
    }]
  }]
  depends_on = [panos_device_group.ground_segment]
}

# The launcher's port, which only the fallback rule names.
resource "panos_service" "launch_control" {
  location   = local.where
  name       = local.proto.service
  protocol   = { (local.proto.transport) = { destination_port = tostring(local.proto.port) } }
  depends_on = [panos_device_group.ground_segment]
}

resource "panos_security_policy" "conduits" {
  location = { device_group = { name = local.group, rulebase = "pre-rulebase" } }
  rules = concat([for r in local.rules : {
    name                  = r.name
    description           = "Conduit ${r.conduit}${length(r.flows) > 0 ? ", carries ${join(", ", r.flows)}" : ""}"
    source_zones          = r.from
    destination_zones     = r.to
    source_addresses      = contains(r.from, "it-ot-dmz") ? [r.dmz] : (length(r.src) > 0 ? r.src : ["any"])
    destination_addresses = contains(r.to, "it-ot-dmz") ? [r.dmz] : (length(r.dst) > 0 ? r.dst : ["any"])
    applications          = r.apps
    services              = r.services
    category              = ["any"]
    action                = r.action
    schedule              = r.schedule
    disabled              = r.disabled
    log_end               = true
    log_setting           = panos_log_forwarding_profile.relays.name
    profile_setting       = r.action == "allow" && length(setintersection(toset(concat(r.from, r.to)), local.up_zones)) > 0 ? { group = [panos_security_profile_group.virtual_patch.name] } : null
    }], [{
    # NE-2.11.1. Control traffic is never legitimate toward the DMZ, so it is refused by
    # name, which lets its detection tell it apart from other denied sessions.
    name                  = "deny-control-system-to-dmz"
    description           = "Deny control system applications toward the IT/OT DMZ"
    source_zones          = [for z, v in local.m.zones : z if !try(v.reserved, false)]
    destination_zones     = ["it-ot-dmz"]
    source_addresses      = ["any"]
    destination_addresses = ["any"]
    applications          = concat(keys(local.m.applications.control_system), local.cmd_apps)
    services              = ["any"]
    category              = ["any"]
    action                = "deny"
    schedule              = null
    disabled              = false
    log_end               = true
    log_setting           = panos_log_forwarding_profile.relays.name
    profile_setting       = null
    }, {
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
    schedule              = null
    disabled              = false
    log_end               = true
    log_setting           = panos_log_forwarding_profile.relays.name
    profile_setting       = null
  }])
  depends_on = [panos_addresses.ground_segment, panos_addresses.station_roles, panos_service.syslog_tls, panos_service.launch_control, panos_application.launch_control, panos_schedule.ot, panos_security_profile_group.virtual_patch]
}
