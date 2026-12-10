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

resource "panos_security_profile_group" "strict" {
  location          = local.where
  name              = "kestrel-strict"
  virus             = ["default"]
  spyware           = ["strict"]
  vulnerability     = ["strict"]
  url_filtering     = [panos_url_filtering_security_profile.kestrel.name]
  wildfire_analysis = ["default"]
}

# Every firewall's logs go to Splunk over TLS, as well as to Panorama. The syslog server
# profile and the config and system log settings live in the hubs' template, so rule
# changes and system events go too. DE-2.7.2.
resource "panos_template" "hubs" {
  location    = { panorama = {} }
  name        = "kestrel-hubs"
  description = "Device settings for the hubs and the alternate site firewall, including their log destinations"
}

# The DoD notice and consent banner on every firewall's administrative logon. ID-2.1.7.
resource "panos_general_settings" "banner" {
  location     = { template = { name = panos_template.hubs.name } }
  login_banner = trimspace(file("${path.module}/../../identity/banner/dod-notice-and-consent.txt"))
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
    profile_setting       = r.action == "allow" ? { group = [panos_security_profile_group.strict.name] } : null
  }]
  depends_on = [panos_addresses.kestrel, panos_external_dynamic_list.owners, panos_custom_url_category.allowed, panos_service.kestrel]
}
