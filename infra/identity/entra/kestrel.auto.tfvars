# KESTREL's administrative units mirror the OU tree in Active Directory. The tenant ID
# is supplied by the pipeline.

admin_groups = {
  "KESTREL IT Operations Account Administrators" = "IT Operations staff who administer team and external accounts, activated just in time"
  "KESTREL Tier 0 Identity Administrators"       = "The named Tier 0 administrators, activated just in time from a privileged access workstation"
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
