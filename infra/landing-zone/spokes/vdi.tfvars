# VDI spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000002"
name            = "vdi"
address_space   = "10.20.32.0/20"

subnets = {
  host-pools        = "10.20.32.0/21"
  private-endpoints = "10.20.40.0/24"
}

tags = {
  owner-team     = "Platform"
  segment        = "VDI"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
