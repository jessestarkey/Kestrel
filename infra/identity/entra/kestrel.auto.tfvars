# KESTREL's administrative units mirror the OU tree in Active Directory. The tenant ID
# is supplied by the pipeline.

admin_groups = {
  "KESTREL IT Operations Account Administrators" = "IT Operations staff who administer team and external accounts, activated just in time"
  "KESTREL Tier 0 Identity Administrators"       = "The named Tier 0 administrators, activated just in time from a privileged access workstation"
  "KESTREL Security Readers"                     = "Security Team read and audit roles across the tenant"
  "KESTREL EDR Responders"                       = "Security Team responders who take endpoint containment actions, activated just in time"
  "KESTREL Containment Operators"                = "Security Team responders who run containment playbooks in Splunk SOAR, activated just in time"
  "KESTREL CSSP Containment Operators"           = "CSSP analysts who run containment playbooks in Splunk SOAR, activated just in time"
}

units = {
  "Tier 0"            = { description = "Tier 0 administrators, break-glass accounts, and Tier 0 service accounts", administered_by = "KESTREL Tier 0 Identity Administrators", hidden = true }
  "Program Office"    = { description = "Program office staff", administered_by = "KESTREL IT Operations Account Administrators" }
  "Platform Team"     = { description = "Platform Team performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "IT Operations"     = { description = "IT Operations performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "Security Team"     = { description = "Security Team performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "Fleet Operations"  = { description = "Fleet Operations performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "Data Team"         = { description = "Data Team performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "ML Team"           = { description = "ML Team performers", administered_by = "KESTREL IT Operations Account Administrators" }
  "Mission Team 1"    = { description = "Mission Team 1 performers, under Payload Vendor A's terms", administered_by = "KESTREL IT Operations Account Administrators" }
  "Mission Team 2"    = { description = "Mission Team 2 performers, under Payload Vendor B's terms", administered_by = "KESTREL IT Operations Account Administrators" }
  "External Partners" = { description = "Coalition partner users, one group per nation", administered_by = "KESTREL IT Operations Account Administrators" }
  "External Support"  = { description = "Vendors, the CSSP, and penetration testers", administered_by = "KESTREL IT Operations Account Administrators" }
}

# The groups the sign-in policies name, synchronized from Active Directory, and the terms
# of use agreement holding the banner. IDs are notional placeholders. ID-2.1.
sign_in_groups = {
  vendor_users         = "00000000-0000-0000-0000-00000000a001"
  partner_users        = "00000000-0000-0000-0000-00000000a002"
  performer_users      = "00000000-0000-0000-0000-00000000a003"
  program_office_users = "00000000-0000-0000-0000-00000000a004"
}
notice_agreement_id = "00000000-0000-0000-0000-00000000a100"

# Each tier's administrator accounts, synchronized from Active Directory. IDs are
# notional placeholders. ID-4.2.
tier_account_groups = {
  tier0_accounts = "00000000-0000-0000-0000-00000000a020"
  tier1_accounts = "00000000-0000-0000-0000-00000000a021"
}

# Each VDI host pool's access package, matching cloud_only in entitlements.yaml. Group IDs
# are notional placeholders for the bundle and approver groups synchronized from Active
# Directory. ID-1.7.
vdi_access = {
  platform  = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a031"], approver_group_id = "00000000-0000-0000-0000-00000000a041" }
  developer = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a032"], approver_group_id = "00000000-0000-0000-0000-00000000a041" }
  ml        = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a033"], approver_group_id = "00000000-0000-0000-0000-00000000a042" }
  cssp      = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a034"], approver_group_id = "00000000-0000-0000-0000-00000000a043" }
  vendor    = { requestor_group_ids = ["00000000-0000-0000-0000-00000000a035"], approver_group_id = "00000000-0000-0000-0000-00000000a044" }
}

# Workload identities with Graph roles, from Platform Prod's spoke output
# workload_principal_ids, the same IDs as landing-zone/spokes/common.tfvars. Notional.
workload_principal_ids = {
  runner-release = "00000000-0000-0000-0000-000000000216"
}

# Each entitlement bundle's groups, synchronized from Active Directory, for the single
# sign-on assignments in sso.tf. Developers have one group per team. IDs are notional
# placeholders. ID-2.3.2.
sso_bundle_groups = {
  imagery-analyst   = ["00000000-0000-0000-0000-00000000a301"]
  signals-analyst   = ["00000000-0000-0000-0000-00000000a302"]
  uas-operator      = ["00000000-0000-0000-0000-00000000a303"]
  developer         = ["00000000-0000-0000-0000-00000000a310", "00000000-0000-0000-0000-00000000a311", "00000000-0000-0000-0000-00000000a312", "00000000-0000-0000-0000-00000000a313", "00000000-0000-0000-0000-00000000a314", "00000000-0000-0000-0000-00000000a315", "00000000-0000-0000-0000-00000000a316"]
  data-scientist    = ["00000000-0000-0000-0000-00000000a304"]
  platform-operator = ["00000000-0000-0000-0000-00000000a305"]
  security-analyst  = ["00000000-0000-0000-0000-00000000a306"]
  it-operations     = ["00000000-0000-0000-0000-00000000a307"]
  data-engineer     = ["00000000-0000-0000-0000-00000000a308"]
  program-office    = ["00000000-0000-0000-0000-00000000a309"]
}

# The reviewer groups the access reviews name, from ../access-reviews.yaml, and the bundle
# groups they cover that no other variable holds. Synchronized from Active Directory. IDs
# are notional placeholders. ID-1.9.
review_groups = {
  issm              = "00000000-0000-0000-0000-00000000a501"
  platform-lead     = "00000000-0000-0000-0000-00000000a502"
  fleet-ops-lead    = "00000000-0000-0000-0000-00000000a503"
  mt1-product-owner = "00000000-0000-0000-0000-00000000a504"
  mt2-product-owner = "00000000-0000-0000-0000-00000000a505"
  team-leads        = "00000000-0000-0000-0000-00000000a506"
  ml-lead           = "00000000-0000-0000-0000-00000000a507"
  data-lead         = "00000000-0000-0000-0000-00000000a508"
  program-manager   = "00000000-0000-0000-0000-00000000a509"
}
review_scope_groups = {
  ot-maintainer      = "00000000-0000-0000-0000-00000000a511"
  cssp-analyst       = "00000000-0000-0000-0000-00000000a512"
  penetration-tester = "00000000-0000-0000-0000-00000000a513"
}
