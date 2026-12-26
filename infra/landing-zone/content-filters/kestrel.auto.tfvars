# The content filter configurations on both Azure OpenAI accounts. IDs are notional
# placeholders, from the hub's spoke list.
prod_subscription_id    = "00000000-0000-0000-0000-000000000006"
devtest_subscription_id = "00000000-0000-0000-0000-000000000005"

tags = {
  owner-team          = "ML"
  segment             = "ML Prod"
  environment         = "prod"
  classification      = "CUI"
  mission-criticality = "mission-essential"
  recovery-objective  = "24h"
  exposure            = "internal"
  end-of-support      = "service-managed"
}
