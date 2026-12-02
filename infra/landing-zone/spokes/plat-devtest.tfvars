# Platform Dev/Test spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000003"
name            = "plat-devtest"
address_space   = "10.20.48.0/20"

subnets = {
  aks               = "10.20.48.0/21"
  workloads         = "10.20.56.0/23"
  private-endpoints = "10.20.58.0/24"
}

tags = {
  owner-team     = "Platform"
  segment        = "Platform Dev/Test"
  environment    = "devtest"
  classification = "CUI"
  criticality    = "tier3"
  end-of-support = "service-managed"
}

# The pipeline's dev/test signing key, used by the team runners. Generated in the vault's HSMs, P-384 under CNSA, rotated yearly (KMP, Section 3).
generated_keys = {
  devtest-signing = { type = "EC-HSM", operations = ["sign", "verify"], rotate_days = 365 }
}

workload_grants = {
  devtest-signing-signer = { principal_id = "00000000-0000-0000-0000-000000000202", object_kind = "key", object_name = "devtest-signing", role = "Key Vault Crypto User" }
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
cluster_admin_group_object_id = "00000000-0000-0000-0000-000000000111"

# Each cluster's etcd key is imported from the nShield HSMs, and KMS needs its current
# version. Stage and the dev/test clusters take node images a day before prod.
clusters = {
  dev = {
    system_pool      = { vm_size = "Standard_D4s_v5", node_count = 2 }
    user_pools       = { apps = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 } }
    etcd_key_version = "00000000000000000000000000000000"
    maintenance_day  = "Saturday"
  }
  test = {
    system_pool      = { vm_size = "Standard_D4s_v5", node_count = 2 }
    user_pools       = { apps = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 } }
    etcd_key_version = "11111111111111111111111111111111"
    maintenance_day  = "Saturday"
  }
  stage = {
    system_pool      = { vm_size = "Standard_D4s_v5", node_count = 2 }
    user_pools       = { apps = { vm_size = "Standard_D8s_v5", min_count = 2, max_count = 6 } }
    etcd_key_version = "22222222222222222222222222222222"
    maintenance_day  = "Saturday"
  }
}
