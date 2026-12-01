# Mission Team 1 Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000008"
name            = "mt1-prod"
address_space   = "10.20.128.0/20"

subnets = {
  aks               = "10.20.128.0/21"
  workloads         = "10.20.136.0/23"
  private-endpoints = "10.20.138.0/24"
}

tags = {
  owner-team     = "Mission Team 1"
  segment        = "Mission Team 1 Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
