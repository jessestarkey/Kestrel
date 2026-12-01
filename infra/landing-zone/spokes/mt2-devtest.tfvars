# Mission Team 2 Dev/Test spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000009"
name            = "mt2-devtest"
address_space   = "10.20.144.0/20"

subnets = {
  aks               = "10.20.144.0/21"
  private-endpoints = "10.20.152.0/24"
}

tags = {
  owner-team     = "Mission Team 2"
  segment        = "Mission Team 2 Dev/Test"
  environment    = "devtest"
  classification = "CUI"
  criticality    = "tier3"
  end-of-support = "service-managed"
}
