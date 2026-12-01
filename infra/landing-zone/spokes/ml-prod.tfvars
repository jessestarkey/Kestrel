# ML Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000006"
name            = "ml-prod"
address_space   = "10.20.96.0/20"

subnets = {
  aks               = "10.20.96.0/21"
  private-endpoints = "10.20.104.0/24"
}

tags = {
  owner-team     = "ML"
  segment        = "ML Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
