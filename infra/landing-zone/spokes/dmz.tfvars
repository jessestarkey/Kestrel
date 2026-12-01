# DMZ spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000001"
name            = "dmz"
address_space   = "10.20.16.0/20"

subnets = {
  edge              = "10.20.16.0/24"
  vdi-brokers       = "10.20.17.0/24"
  cds-gateway       = "10.20.18.0/27"
  private-endpoints = "10.20.19.0/24"
  apim              = "10.20.20.0/27"
}

tags = {
  owner-team     = "Platform"
  segment        = "DMZ"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
