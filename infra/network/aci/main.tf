# The mission data center's ACI fabric policy. NE-1.5.2.
#
# Built from ../segments.yaml and ../flows.yaml. One tenant and one VRF hold every data
# center segment as its own endpoint group, with its own bridge domain and gateway. The
# VRF enforces policy, so two endpoint groups talk only where a contract in flows.yaml
# joins them, and everything else is denied. Traffic leaving the fabric reaches the hub
# PA-Series pair through one external endpoint group, and the rule base decides it
# there. The alternate site has no fabric: its firewall zones carry its segments.
#
# The L3Out's node and interface profiles, its routing to the firewall pair, and the
# fabric's access policies are set once at build under a change record and are not
# managed here.

provider "aci" {
  url         = var.apic_url
  username    = var.apic_user
  cert_name   = var.apic_cert_name
  private_key = var.apic_private_key
}

locals {
  segments = { for s in yamldecode(file("${path.module}/../segments.yaml")).segments : s.id => s if s.site == "data_center" }
  flows    = yamldecode(file("${path.module}/../flows.yaml"))
  dc       = local.flows.datacenter
  ports    = local.flows.ports

  # Each contract's filter entries, one per protocol and port.
  entries = merge([
    for c in local.dc.contracts : {
      for p in distinct(flatten([for n in c.ports : local.ports[n]])) :
      "${c.name}/${p}" => { contract = c.name, prot = split("/", p)[0], port = split("/", p)[1] }
    }
  ]...)

  # Each endpoint group's place in each contract.
  bindings = merge(
    { for c in local.dc.contracts : "${c.name}/${c.provider}/provider" => { contract = c.name, epg = c.provider, type = "provider" } },
    merge([for c in local.dc.contracts : { for e in c.consumers : "${c.name}/${e}/consumer" => { contract = c.name, epg = e, type = "consumer" } }]...),
  )
}

resource "aci_tenant" "kestrel" {
  name        = local.dc.tenant
  description = "KESTREL mission data center"
}

resource "aci_vrf" "mission" {
  parent_dn                       = aci_tenant.kestrel.id
  name                            = local.dc.vrf
  policy_control_enforcement_mode = "enforced"
}

resource "aci_bridge_domain" "segment" {
  for_each  = local.segments
  parent_dn = aci_tenant.kestrel.id
  name      = "bd-${each.key}"
  relation_to_vrf = {
    vrf_name = aci_vrf.mission.name
  }
}

# Each segment's gateway is the first address in its range.
resource "aci_subnet" "gateway" {
  for_each  = local.segments
  parent_dn = aci_bridge_domain.segment[each.key].id
  ip        = "${cidrhost(each.value.range, 1)}/${split("/", each.value.range)[1]}"
  scope     = ["private"]
}

resource "aci_application_profile" "mission" {
  parent_dn = aci_tenant.kestrel.id
  name      = "kestrel-segments"
}

resource "aci_application_epg" "segment" {
  for_each    = local.segments
  parent_dn   = aci_application_profile.mission.id
  name        = each.key
  description = each.value.holds
  relation_to_bridge_domain = {
    bridge_domain_name = aci_bridge_domain.segment[each.key].name
  }
}

resource "aci_filter" "contract" {
  for_each  = { for c in local.dc.contracts : c.name => c }
  tenant_dn = aci_tenant.kestrel.id
  name      = "flt-${each.key}"
}

resource "aci_filter_entry" "port" {
  for_each    = local.entries
  filter_dn   = aci_filter.contract[each.value.contract].id
  name        = replace(each.key, "/", "-")
  ether_t     = "ipv4"
  prot        = each.value.prot
  d_from_port = split("-", each.value.port)[0]
  d_to_port   = reverse(split("-", each.value.port))[0]
}

resource "aci_contract" "flow" {
  for_each  = { for c in local.dc.contracts : c.name => c }
  tenant_dn = aci_tenant.kestrel.id
  name      = each.key
  scope     = "context"
}

resource "aci_contract_subject" "flow" {
  for_each                     = aci_contract.flow
  contract_dn                  = each.value.id
  name                         = "flows"
  rev_flt_ports                = "yes"
  relation_vz_rs_subj_filt_att = [aci_filter.contract[each.key].id]
}

resource "aci_epg_to_contract" "binding" {
  for_each           = local.bindings
  application_epg_dn = aci_application_epg.segment[each.value.epg].id
  contract_dn        = aci_contract.flow[each.value.contract].id
  contract_type      = each.value.type
}

# Traffic between a segment and anywhere outside the fabric goes through the hub
# firewall, whose rule base decides it. The fabric admits IP between each segment and
# the firewall's external endpoint group, and nothing between segments.
resource "aci_filter" "any_ip" {
  tenant_dn = aci_tenant.kestrel.id
  name      = "flt-any-ip"
}

resource "aci_filter_entry" "any_ip" {
  filter_dn = aci_filter.any_ip.id
  name      = "ip"
  ether_t   = "ip"
}

resource "aci_contract" "hub_firewall" {
  tenant_dn = aci_tenant.kestrel.id
  name      = local.dc.hub_firewall_contract
  scope     = "context"
}

resource "aci_contract_subject" "hub_firewall" {
  contract_dn                  = aci_contract.hub_firewall.id
  name                         = "to-hub-firewall"
  relation_vz_rs_subj_filt_att = [aci_filter.any_ip.id]
}

resource "aci_epg_to_contract" "hub_firewall" {
  for_each           = local.segments
  application_epg_dn = aci_application_epg.segment[each.key].id
  contract_dn        = aci_contract.hub_firewall.id
  contract_type      = "consumer"
}

resource "aci_l3_outside" "hub_firewall" {
  tenant_dn              = aci_tenant.kestrel.id
  name                   = "l3out-hub-firewall"
  relation_l3ext_rs_ectx = aci_vrf.mission.id
}

resource "aci_external_network_instance_profile" "hub_firewall" {
  l3_outside_dn       = aci_l3_outside.hub_firewall.id
  name                = "hub-firewall"
  relation_fv_rs_prov = [aci_contract.hub_firewall.id]
}

resource "aci_l3_ext_subnet" "everything" {
  external_network_instance_profile_dn = aci_external_network_instance_profile.hub_firewall.id
  ip                                   = "0.0.0.0/0"
  scope                                = ["import-security"]
}

# Quarantine, from ../../response/isolation.yaml. RS-3.2.1.
#
# Each segment the file does not exclude has a microsegmented endpoint group on its own
# bridge domain. Splunk SOAR moves a host into it by adding an IP attribute, which the
# fabric applies without a change to this root. The group consumes only the contracts
# that keep the host visible, plus the hub firewall contract, so the rule base's
# quarantine rules decide what leaves the fabric. Hosts inside it cannot reach each other.
locals {
  fabric_quarantine = yamldecode(file("${path.module}/../../response/isolation.yaml")).enforcement_points.fabric
  quarantined       = { for k, v in local.segments : k => v if !contains([for e in local.fabric_quarantine.excluded : e.segment], k) }
  quarantine_bindings = merge([for k in keys(local.quarantined) : {
    for c in local.fabric_quarantine.consumes : "${k}/${c}" => { segment = k, contract = c }
  }]...)
}

resource "aci_application_epg" "quarantine" {
  for_each                 = local.quarantined
  parent_dn                = aci_application_profile.mission.id
  name                     = "${each.key}${local.fabric_quarantine.group_suffix}"
  description              = "Quarantine for ${each.key}, RS-3.2.1"
  useg_epg                 = "yes"
  intra_epg_isolation      = "enforced"
  epg_useg_block_statement = { match = "any" }
  relation_to_bridge_domain = {
    bridge_domain_name = aci_bridge_domain.segment[each.key].name
  }
}

resource "aci_epg_to_contract" "quarantine" {
  for_each           = local.quarantine_bindings
  application_epg_dn = aci_application_epg.quarantine[each.value.segment].id
  contract_dn        = aci_contract.flow[each.value.contract].id
  contract_type      = "consumer"
}

resource "aci_epg_to_contract" "quarantine_hub" {
  for_each           = aci_application_epg.quarantine
  application_epg_dn = each.value.id
  contract_dn        = aci_contract.hub_firewall.id
  contract_type      = "consumer"
}

# The APIC's management plane, from ../device-baselines.yaml. NE-1.2.2.
#
# Administrators sign in against two domain controllers over LDAPS, with the local
# account of last resort only at the console. Three failures in 15 minutes block the
# account for 15 minutes, and an idle session ends after 10 minutes.
locals {
  mp = yamldecode(file("${path.module}/../device-baselines.yaml")).management_plane
}

resource "aci_ldap_provider" "directory" {
  for_each             = { for s in local.mp.directory.servers : s.name => s }
  name                 = each.value.address
  type                 = "ldap"
  port                 = tostring(local.mp.directory.port)
  enable_ssl           = local.mp.directory.tls ? "yes" : "no"
  ssl_validation_level = local.mp.directory.verify_certificate ? "strict" : "permissive"
  basedn               = local.mp.directory.base_dn
  rootdn               = var.ldap_bind_dn
  key                  = var.ldap_bind_password
  attribute            = "memberOf"
  filter               = "${local.mp.directory.login_attribute}=$userid"
}

resource "aci_rest_managed" "directory_group" {
  dn         = "uni/userext/ldapext/ldapprovidergroup-kestrel-directory"
  class_name = "aaaLdapProviderGroupP"
  content    = { name = "kestrel-directory" }
}

resource "aci_login_domain_provider" "directory" {
  for_each  = { for i, s in local.mp.directory.servers : s.name => { address = s.address, order = i + 1 } }
  parent_dn = aci_rest_managed.directory_group.dn
  name      = aci_ldap_provider.directory[each.key].name
  order     = tostring(each.value.order)
}

resource "aci_login_domain" "directory" {
  name           = "KESTREL"
  realm          = "ldap"
  provider_group = "kestrel-directory"
  depends_on     = [aci_login_domain_provider.directory]
}

resource "aci_default_authentication" "directory" {
  realm          = "ldap"
  provider_group = "kestrel-directory"
  fallback_check = "false"
  depends_on     = [aci_login_domain_provider.directory]
}

resource "aci_console_authentication" "local" {
  realm = "local"
}

resource "aci_global_security" "kestrel" {
  ui_idle_timeout_seconds    = tostring(local.mp.idle_timeout_minutes * 60)
  enable_login_block         = "enable"
  max_failed_attempts        = tostring(local.mp.lockout.failed_attempts)
  max_failed_attempts_window = tostring(local.mp.lockout.lockout_minutes)
  block_duration             = tostring(local.mp.lockout.lockout_minutes)
}

# The fabric's configuration, exported every night as JSON to the remote location the
# backup server stages exports in, where the dc-apic-exports Veeam job copies it under the
# 24h policy. RC-1.3.1, under infra/backup/exports.yaml. The remote location and its SFTP
# credential are set once at build under a change record, like the L3Out, so the export
# names it by DN. Secure fields are left out, since the fabric's credentials are restored
# from CyberArk rather than from a file.
resource "aci_trigger_scheduler" "config_export" {
  name        = "kestrel-nightly-export"
  description = "Nightly configuration export, RC-1.3.1"
}

resource "aci_recurring_window" "config_export" {
  scheduler_dn = aci_trigger_scheduler.config_export.id
  name         = "nightly"
  day          = "every-day"
  hour         = "1"
  minute       = "0"
}

resource "aci_configuration_export_policy" "nightly" {
  name                                = "kestrel-nightly-export"
  description                         = "Nightly fabric export to the backup server, RC-1.3.1"
  format                              = "json"
  snapshot                            = "no"
  include_secure_fields               = "no"
  admin_st                            = "untriggered"
  relation_config_rs_remote_path      = var.export_remote_path_dn
  relation_config_rs_export_scheduler = aci_trigger_scheduler.config_export.id
}

# Storm control for every access port, from ../ddos.yaml. NE-2.5.4. Broadcast, multicast,
# and unknown unicast each have their own limit, as a percentage of the port's bandwidth,
# and a port that passes one shuts down until an operator clears it. The access port
# policy groups are set once at build like the L3Out, so each takes this policy under
# the change record. The attribute names are the APIC object model's for stormctrlIfPol.
locals {
  storm = yamldecode(file("${path.module}/../ddos.yaml")).storm_control
}

resource "aci_rest_managed" "storm_control" {
  dn         = "uni/infra/stormctrlifp-${local.storm.policy}"
  class_name = "stormctrlIfPol"
  content = {
    name                     = local.storm.policy
    descr                    = "Per-port flood limits, NE-2.5.4"
    isUcMcBcStormPktCfgValid = "Valid"
    rateType                 = "percentage"
    bcRate                   = format("%.6f", local.storm.broadcast_percent)
    bcBurstRate              = format("%.6f", local.storm.broadcast_percent)
    mcRate                   = format("%.6f", local.storm.multicast_percent)
    mcBurstRate              = format("%.6f", local.storm.multicast_percent)
    uucRate                  = format("%.6f", local.storm.unknown_unicast_percent)
    uucBurstRate             = format("%.6f", local.storm.unknown_unicast_percent)
    stormCtrlAction          = local.storm.action
  }
}

output "endpoint_groups" {
  value = { for k, v in aci_application_epg.segment : k => v.id }
}
