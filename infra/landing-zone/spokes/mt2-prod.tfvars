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
  owner-team          = "Mission Team 2"
  segment             = "Mission Team 2 Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "internal"
  end-of-support      = "service-managed"
  payload-vendor      = "Payload Vendor B"
}

# Dedicated hosts, since IL5 requires them for every virtual machine in the US Gov
# regions. One regional group spreads its hosts over two fault domains, and every
# node pool below runs on it. DI-3.2.2 and DI-3.2.4.
host_groups = {
  nodes = { fault_domains = 2 }
}

hosts = {
  nodes-1 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 0 }
  nodes-2 = { group = "nodes", sku = "DSv5-Type1", fault_domain = 1 }
}

# The owning team's PIM-eligible cluster administration group.
cluster_admin_group_object_id = "00000000-0000-0000-0000-000000000114"

# Each cluster's etcd key is imported from the nShield HSMs, and KMS needs its current
# version. Stage and the dev/test clusters take node images a day before prod.
clusters = {
  prod = {
    system_pool      = { vm_size = "Standard_D4s_v5", node_count = 2 }
    user_pools       = { apps = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 } }
    etcd_key_version = "00000000000000000000000000000000"
    maintenance_day  = "Sunday"
  }
}
