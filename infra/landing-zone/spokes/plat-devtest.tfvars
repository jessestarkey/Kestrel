# Platform Dev/Test spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000003"
name            = "plat-devtest"
address_space   = "10.20.48.0/20"

subnets = {
  aks               = "10.20.48.0/21"
  workloads         = "10.20.56.0/23"
  private-endpoints = "10.20.58.0/24"
}

tags = {
  owner-team     = "Platform"
  segment        = "Platform Dev/Test"
  environment    = "devtest"
  classification = "CUI"
  criticality    = "tier3"
  end-of-support = "service-managed"
}
