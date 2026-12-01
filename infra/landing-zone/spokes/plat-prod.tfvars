# Platform Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000004"
name            = "plat-prod"
address_space   = "10.20.64.0/20"

subnets = {
  aks               = "10.20.64.0/21"
  workloads         = "10.20.72.0/23"
  dns               = "10.20.74.0/28"
  private-endpoints = "10.20.75.0/24"
}

tags = {
  owner-team     = "Platform"
  segment        = "Platform Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
