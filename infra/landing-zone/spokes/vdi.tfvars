# VDI spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000002"
name            = "vdi"
address_space   = "10.20.32.0/20"

# One subnet per host pool inside the pools' 10.20.32.0/21, so the rule base can admit
# one pool without the others (POAM-2028-001). NE-2.7.4, under infra/network/remote-access.yaml.
subnets = {
  pool-platform     = "10.20.32.0/24"
  pool-developer    = "10.20.33.0/24"
  pool-ml           = "10.20.34.0/24"
  pool-cssp         = "10.20.35.0/24"
  pool-vendor       = "10.20.36.0/24"
  private-endpoints = "10.20.40.0/24"
  image-build       = "10.20.41.0/27"
}

tags = {
  owner-team          = "Platform"
  segment             = "VDI"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-critical"
  recovery-objective  = "4h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}

# Dedicated hosts for the session hosts and the image build VM, since IL5 requires them
# for every virtual machine in the US Gov regions. DI-3.2.1.
host_groups = {
  desktops = { fault_domains = 2 }
}

hosts = {
  desktops-1 = { group = "desktops", sku = "DSv5-Type1", fault_domain = 0 }
  desktops-2 = { group = "desktops", sku = "DSv5-Type1", fault_domain = 1 }
}
