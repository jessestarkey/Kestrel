# Mission Team 2 Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000010"
name            = "mt2-prod"
address_space   = "10.20.160.0/20"

# The agent tools' container groups run in a subnet delegated to Container Instances.
delegations = {
  agent-tools = "Microsoft.ContainerInstance/containerGroups"
}

subnets = {
  aks               = "10.20.160.0/21"
  agent-tools       = "10.20.168.0/24"
  private-endpoints = "10.20.169.0/24"
}

tags = {
  owner-team     = "Mission Team 2"
  segment        = "Mission Team 2 Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}
