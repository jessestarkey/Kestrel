# ML Dev/Test spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000005"
name            = "ml-devtest"
address_space   = "10.20.80.0/20"

subnets = {
  aks               = "10.20.80.0/21"
  training          = "10.20.88.0/22"
  private-endpoints = "10.20.92.0/24"
}

tags = {
  owner-team     = "ML"
  segment        = "ML Dev/Test"
  environment    = "devtest"
  classification = "CUI"
  criticality    = "tier2"
  end-of-support = "service-managed"
}
