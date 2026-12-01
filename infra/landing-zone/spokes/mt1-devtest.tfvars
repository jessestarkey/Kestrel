# Mission Team 1 Dev/Test spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000007"
name            = "mt1-devtest"
address_space   = "10.20.112.0/20"

subnets = {
  aks               = "10.20.112.0/21"
  private-endpoints = "10.20.120.0/24"
}

tags = {
  owner-team     = "Mission Team 1"
  segment        = "Mission Team 1 Dev/Test"
  environment    = "devtest"
  classification = "CUI"
  criticality    = "tier3"
  end-of-support = "service-managed"
}
