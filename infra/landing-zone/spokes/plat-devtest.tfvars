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
