# KESTREL's shared rule base, applied through Panorama. NE-1.1.1, NE-1.1.2, NE-2.4.6,
# and NE-2.4.7.
#
# Everything here comes from ../rulebase.yaml, which check_rulebase.py tests. The
# pipeline applies this root over F35 after a merge request with a second reviewer,
# and changes to the shared rule base go to the Configuration Control Board first.
# The API key reaches the provider from the pipeline, never from this repository.

provider "panos" {
  hostname = var.panorama_hostname
}

locals {
  rb    = yamldecode(file("${path.module}/../rulebase.yaml"))
  where = { device_group = { name = local.rb.device_group } }
  # The data center's heavy forwarders receive every firewall's logs. DE-2.7.2.
  forwarders  = yamldecode(file("${path.module}/../../splunk/platform.yaml")).heavy_forwarders.data_center.hosts
  syslog_port = [for s in yamldecode(file("${path.module}/../../splunk/sources.yaml")).sources : s.listen.port if s.id == "firewalls"][0]
  log_types   = ["traffic", "threat", "url", "wildfire", "data", "decryption", "auth"]

  # Intrusion prevention. Each allow rule takes the profile group its path's mode names.
  # East-west is between two spokes other than the DMZ, and every other path blocks.
  tp     = yamldecode(file("${path.module}/../threat-prevention.yaml"))
  spokes = setsubtract(toset(local.rb.zones.spokes), ["dmz"])
  path_of = { for r in local.rb.rules : r.name => (
    contains(r.to, "outside") ? "outbound" :
    contains(r.from, "outside") || contains(r.from, "dmz") ? "inbound" :
    length(setsubtract(toset(r.from), local.spokes)) == 0 && length(setsubtract(toset(r.to), toset(local.rb.zones.spokes))) == 0 ? "east-west" :
    "circuit"
  ) }
  group_of = { for n, p in local.path_of : n => local.tp.rule_sets[local.tp.modes[p].mode].group }

  # Signature narrowings, NE-3.2.5. Each exempts the host addresses of its named address
  # objects from one signature in one rule set's profile, and keeps the signature's own
  # action for every other address. A narrowing for the sensors is set in Corelight.
  narrowings = [for n in try(local.tp.tuning.narrowings, []) : n if n.profile != "sensor"]
  exempt_hosts = { for n in local.narrowings : tostring(n.threat_id) => flatten([
    for a in n.exempt : [for i in range(pow(2, 32 - tonumber(split("/", local.rb.addresses[a])[1]))) : cidrhost(local.rb.addresses[a], i)]
  ]) }

  # Zone protection, from ../ddos.yaml. NE-2.5.1 and NE-2.5.4. Each zone takes its
  # class's flood thresholds, as [alarm, activate, maximal] packets per second.
  ddos          = yamldecode(file("${path.module}/../ddos.yaml")).zone_protection
  zone_profiles = merge([for c in values(local.ddos.classes) : { for z in c.zones : z => c.flood }]...)

  # Device management, from ../device-baselines.yaml. NE-1.2.2.
  mp = yamldecode(file("${path.module}/../device-baselines.yaml")).management_plane
}

resource "panos_device_group" "hubs" {
  location    = { panorama = {} }
  name        = local.rb.device_group
  description = "The cloud hub VM-Series pair, the data center hub PA-Series pair, and the alternate site firewall"
}

resource "panos_addresses" "kestrel" {
  location = local.where
  addresses = merge(
    { for k, v in local.rb.addresses : k => { ip_netmask = v } },
    { for k, v in local.rb.fqdn_addresses : k => { fqdn = v } },
  )
  depends_on = [panos_device_group.hubs]
}

# The quarantine group, RS-3.2.1. Membership comes from tags the SOAR quarantine identity
# registers on an address, so containment and release need no commit.
resource "panos_address_group" "dynamic" {
  for_each    = try(local.rb.dynamic_groups, {})
  location    = local.where
  name        = each.key
  description = "Tagged by ${each.value.tagged_by}"
  dynamic     = { filter = each.value.filter }
  depends_on  = [panos_device_group.hubs]
}

resource "panos_external_dynamic_list" "owners" {
  for_each = local.rb.dynamic_lists
  location = local.where
  name     = each.key
  type = {
    ip = {
      description = each.value.source
      url         = var.dynamic_list_urls[each.key]
      recurring   = { hourly = {} }
    }
  }
  depends_on = [panos_device_group.hubs]
}

resource "panos_custom_url_category" "allowed" {
  for_each    = local.rb.url_categories
  location    = local.where
  name        = each.key
  description = "Allowed outside destinations for ${join(", ", each.value.flows)}"
  type        = "URL List"
  list        = each.value.urls
  depends_on  = [panos_device_group.hubs]
}

resource "panos_url_filtering_security_profile" "kestrel" {
  location    = local.where
  name        = "kestrel-url"
  description = "Blocks known-bad categories. Allowed destinations are set by the rules."
  block       = local.rb.url_filtering.block
  depends_on  = [panos_device_group.hubs]
}

# Threat Prevention's rule sets, one profile group per mode, from ../threat-prevention.yaml.
# The block set resets serious matches, and the alert set only logs the same signatures.
# NE-3.2.1, NE-3.2.3, and NE-3.2.4.
resource "panos_vulnerability_security_profile" "kestrel" {
  for_each    = local.tp.rule_sets
  location    = local.where
  name        = each.value.vulnerability
  description = "KESTREL ${each.key} rule set"
  rules = [for r in each.value.rules : {
    name     = r.name
    severity = r.severity
    host     = "any"
    category = "any"
    action   = { (replace(r.action, "-", "_")) = {} }
  }]
  threat_exception = [for n in local.narrowings : {
    name      = tostring(n.threat_id)
    action    = { default = {} }
    exempt_ip = [for ip in local.exempt_hosts[tostring(n.threat_id)] : { name = ip }]
  } if n.profile == "vulnerability" && n.rule_set == each.key]
  depends_on = [panos_device_group.hubs]
}

resource "panos_anti_spyware_security_profile" "kestrel" {
  for_each    = local.tp.rule_sets
  location    = local.where
  name        = each.value.spyware
  description = "KESTREL ${each.key} rule set"
  rules = [for r in each.value.rules : {
    name     = r.name
    severity = r.severity
    category = "any"
    action   = { (replace(r.action, "-", "_")) = {} }
  }]
  threat_exception = [for n in local.narrowings : {
    name      = tostring(n.threat_id)
    action    = { default = {} }
    exempt_ip = [for ip in local.exempt_hosts[tostring(n.threat_id)] : { name = ip }]
  } if n.profile == "spyware" && n.rule_set == each.key]
  depends_on = [panos_device_group.hubs]
}

resource "panos_security_profile_group" "kestrel" {
  for_each          = local.tp.rule_sets
  location          = local.where
  name              = each.value.group
  virus             = ["default"]
  spyware           = [panos_anti_spyware_security_profile.kestrel[each.key].name]
  vulnerability     = [panos_vulnerability_security_profile.kestrel[each.key].name]
  url_filtering     = [panos_url_filtering_security_profile.kestrel.name]
  wildfire_analysis = ["default"]
}

# Applications and threats content, installed after the threshold on every firewall in
# the template. NE-3.2.1.
resource "panos_dynamic_updates" "content" {
  location = { template = { name = panos_template.hubs.name } }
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

# Every firewall's logs go to Splunk over TLS, as well as to Panorama. The syslog server
# profile and the config and system log settings live in the hubs' template, so rule
# changes and system events go too. DE-2.7.2.
resource "panos_template" "hubs" {
  location    = { panorama = {} }
  name        = "kestrel-hubs"
  description = "Device settings for the hubs and the alternate site firewall, including their log destinations"
}

# One zone protection profile for every zone on the hubs, named for its zone. A flood
# entering a zone is alarmed, then throttled, then dropped at its class's rates, so no
# spoke can flood the hub, another spoke, or ML Prod's endpoints. SYN floods are met with
# SYN cookies, so legitimate handshakes still complete. Spoofed source addresses are
# discarded. Each zone names its profile in the template's zone settings, which were
# built with the hubs' interfaces and are set to it under the change record. NE-2.5.1
# and NE-2.5.4.
resource "panos_zone_protection_profile" "zone" {
  for_each         = local.zone_profiles
  location         = { template = { name = panos_template.hubs.name } }
  name             = "kestrel-zp-${each.key}"
  description      = "Flood thresholds and spoofing protection for the ${each.key} zone"
  discard_ip_spoof = local.ddos.discard_ip_spoof
  strict_ip_check  = local.ddos.strict_ip_check
  flood = {
    tcp_syn = {
      enable      = true
      syn_cookies = { alarm_rate = each.value.tcp_syn[0], activate_rate = each.value.tcp_syn[1], maximal_rate = each.value.tcp_syn[2] }
    }
    udp = {
      enable = true
      red    = { alarm_rate = each.value.udp[0], activate_rate = each.value.udp[1], maximal_rate = each.value.udp[2] }
    }
    icmp = {
      enable = true
      red    = { alarm_rate = each.value.icmp[0], activate_rate = each.value.icmp[1], maximal_rate = each.value.icmp[2] }
    }
    other_ip = {
      enable = true
      red    = { alarm_rate = each.value.other_ip[0], activate_rate = each.value.other_ip[1], maximal_rate = each.value.other_ip[2] }
    }
  }
}

# The DoD notice and consent banner on every firewall's administrative logon. ID-2.1.7.
resource "panos_general_settings" "banner" {
  location     = { template = { name = panos_template.hubs.name } }
  login_banner = trimspace(file("${path.module}/../../identity/banner/dod-notice-and-consent.txt"))
}

# Administrators sign in against two domain controllers over LDAPS, and three failures
# lock the account for 15 minutes. The local account of last resort stays in the local
# database, outside this profile. NE-1.2.2.
resource "panos_ldap_profile" "directory" {
  location                  = { template = { name = panos_template.hubs.name } }
  name                      = "kestrel-directory"
  ldap_type                 = "active-directory"
  base                      = local.mp.directory.base_dn
  bind_dn                   = var.ldap_bind_dn
  bind_password             = var.ldap_bind_password
  ssl                       = local.mp.directory.tls
  verify_server_certificate = local.mp.directory.verify_certificate
  servers = [for s in local.mp.directory.servers : {
    name    = s.name
    address = s.address
    port    = local.mp.directory.port
  }]
}

resource "panos_authentication_profile" "administrators" {
  location = { template = { name = panos_template.hubs.name } }
  name     = "kestrel-administrators"
  method = {
    ldap = {
      server_profile  = panos_ldap_profile.directory.name
      login_attribute = local.mp.directory.login_attribute
    }
  }
  lockout = {
    failed_attempts = local.mp.lockout.failed_attempts
    lockout_time    = local.mp.lockout.lockout_minutes
  }
  allow_list = ["all"]
}

resource "panos_syslog_profile" "splunk" {
  location = { template = { name = panos_template.hubs.name } }
  name     = "kestrel-splunk"
  servers = [for i, h in local.forwarders : {
    name      = "splunk-hf-${i + 1}"
    server    = h
    port      = local.syslog_port
    transport = "SSL"
    format    = "BSD"
    facility  = "LOG_USER"
  }]
}

resource "panos_log_forwarding_profile" "splunk" {
  location    = local.where
  name        = "kestrel-splunk"
  description = "Every log type to Splunk and to Panorama"
  match_list = [for t in local.log_types : {
    name             = "${t}-to-splunk"
    log_type         = t
    filter           = "All Logs"
    send_syslog      = [panos_syslog_profile.splunk.name]
    send_to_panorama = true
  }]
  depends_on = [panos_device_group.hubs]
}

resource "panos_config_log_settings" "splunk" {
  location         = { template = { name = panos_template.hubs.name } }
  name             = "config-to-splunk"
  description      = "Every configuration change, including rule changes"
  filter           = "All Logs"
  syslog_profiles  = [panos_syslog_profile.splunk.name]
  send_to_panorama = true
}

resource "panos_system_log_settings" "splunk" {
  location         = { template = { name = panos_template.hubs.name } }
  name             = "system-to-splunk"
  description      = "Every system event"
  filter           = "All Logs"
  syslog_profiles  = [panos_syslog_profile.splunk.name]
  send_to_panorama = true
}

# The log-forwarding services the rule base names. TLS hides syslog, so App-ID sees it as
# ssl, whose default port is 443. The log rules name these ports instead.
resource "panos_service" "kestrel" {
  for_each    = try(local.rb.services, {})
  location    = local.where
  name        = each.key
  description = "Port ${each.value.port} for log forwarding to Splunk"
  protocol    = { (each.value.protocol) = { destination_port = tostring(each.value.port) } }
}

resource "panos_security_policy" "shared" {
  location = { device_group = { name = local.rb.device_group, rulebase = "pre-rulebase" } }
  rules = [for r in local.rb.rules : {
    name                  = r.name
    description           = length(r.flows) > 0 ? "Carries ${join(", ", r.flows)}" : "Deny"
    source_zones          = r.from
    destination_zones     = r.to
    source_addresses      = r.source
    destination_addresses = r.destination
    applications          = r.applications
    services              = try(r.services, ["application-default"])
    category              = [try(r.url_category, "any")]
    action                = r.action
    log_end               = true
    log_setting           = panos_log_forwarding_profile.splunk.name
    profile_setting       = r.action == "allow" ? { group = [local.group_of[r.name]] } : null
  }]
  depends_on = [panos_addresses.kestrel, panos_address_group.dynamic, panos_external_dynamic_list.owners, panos_custom_url_category.allowed, panos_service.kestrel, panos_security_profile_group.kestrel]
}

# Outbound TLS inspection, from the decryption section of ../rulebase.yaml. NE-2.4.8.
# The profile refuses any server KESTREL could not trust directly, under the KMP's TLS
# baseline. The rules run in order: the workload exemption, then each exempt outbound
# rule, then each decrypted one. Each mirrors its security rule's zones, addresses, and
# category, so decryption follows the traffic the rule base admits.
locals {
  dx    = local.rb.decryption
  rule  = { for r in local.rb.rules : r.name => r }
  inner = concat(local.rb.zones.spokes, local.rb.zones.sites)
  decryption_rules = concat(
    [{
      name                  = local.dx.workload_exemption.name
      description           = local.dx.workload_exemption.reason
      source_zones          = local.inner
      destination_zones     = local.inner
      source_addresses      = ["any"]
      destination_addresses = ["any"]
      category              = ["any"]
      services              = ["any"]
      action                = "no-decrypt"
    }],
    [for x in local.dx.exempt : {
      name                  = "no-decrypt-${x.rule}"
      description           = x.reason
      source_zones          = local.rule[x.rule].from
      destination_zones     = local.rule[x.rule].to
      source_addresses      = local.rule[x.rule].source
      destination_addresses = local.rule[x.rule].destination
      category              = [try(local.rule[x.rule].url_category, "any")]
      services              = try(local.rule[x.rule].services, ["service-https"])
      action                = "no-decrypt"
    }],
    [for n in local.dx.decrypt : {
      name                  = "decrypt-${n}"
      description           = "Decrypts and inspects ${join(", ", local.rule[n].flows)}"
      source_zones          = local.rule[n].from
      destination_zones     = local.rule[n].to
      source_addresses      = local.rule[n].source
      destination_addresses = local.rule[n].destination
      category              = [try(local.rule[n].url_category, "any")]
      services              = try(local.rule[n].services, ["service-https"])
      action                = "decrypt"
    }],
  )
}

resource "panos_decryption_profile" "forward_proxy" {
  location              = { device_group = { name = local.rb.device_group } }
  name                  = local.dx.profile.name
  ssl_forward_proxy     = local.dx.profile.forward_proxy
  ssl_protocol_settings = local.dx.profile.protocol
  depends_on            = [panos_device_group.hubs]
}

resource "panos_decryption_policy" "outbound" {
  location = { device_group = { name = local.rb.device_group, rulebase = "pre-rulebase" } }
  rules = [for r in local.decryption_rules : merge(r, {
    type        = { ssl_forward_proxy = {} }
    profile     = r.action == "decrypt" ? panos_decryption_profile.forward_proxy.name : null
    log_success = true
    log_fail    = true
    log_setting = panos_log_forwarding_profile.splunk.name
  })]
  depends_on = [panos_addresses.kestrel, panos_address_group.dynamic, panos_external_dynamic_list.owners, panos_custom_url_category.allowed, panos_service.kestrel]
}
