# Platform Prod spoke. Addresses are illustrative, from the notional plan 10.20.0.0/16.
subscription_id = "00000000-0000-0000-0000-000000000004"
name            = "plat-prod"
address_space   = "10.20.64.0/20"

subnets = {
  aks               = "10.20.64.0/21"
  workloads         = "10.20.72.0/23"
  dns               = "10.20.74.0/28"
  private-endpoints = "10.20.75.0/24"
}

tags = {
  owner-team     = "Platform"
  segment        = "Platform Prod"
  environment    = "prod"
  classification = "CUI"
  criticality    = "tier1"
  end-of-support = "service-managed"
}

# The pipeline's release signing key, used by the protected release runner. Generated in the vault's HSMs, P-384 under CNSA, rotated yearly (KMP, Section 3).
generated_keys = {
  release-signing = { type = "EC-HSM", operations = ["sign", "verify"], rotate_days = 365 }
}

workload_grants = {
  release-signing-signer = { principal_id = "00000000-0000-0000-0000-000000000201", object_kind = "key", object_name = "release-signing", role = "Key Vault Crypto User" }
}
