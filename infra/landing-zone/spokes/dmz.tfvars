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
  owner-team          = "Platform"
  segment             = "DMZ"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "public"
  end-of-support      = "service-managed"
}

# Secrets the DMZ vault holds, imported by the Tier 0 administrators rather than generated.
# The edge's gateway reads both, under its grants in infra/identity/workloads.yaml.
held_secrets = {
  edge-tls        = "The DoD PKI server certificate the edge presents"
  kestrel-root-ca = "The program root, which the edge verifies backends against"
}
