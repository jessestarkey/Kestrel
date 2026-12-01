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
    services              = ["application-default"]
    category              = [try(r.url_category, "any")]
    action                = r.action
    log_end               = true
    profile_setting       = r.action == "allow" ? { group = [panos_security_profile_group.strict.name] } : null
  }]
  depends_on = [panos_addresses.kestrel, panos_external_dynamic_list.owners, panos_custom_url_category.allowed]
}
