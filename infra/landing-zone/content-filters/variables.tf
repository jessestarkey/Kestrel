variable "prod_subscription_id" {
  description = "The ML Prod spoke's subscription, which holds oai-kestrel-ml-prod."
  type        = string
}

variable "devtest_subscription_id" {
  description = "The ML Dev/Test spoke's subscription, which holds oai-kestrel-ml-devtest."
  type        = string
}

variable "tags" {
  type = map(string)
}

variable "state_passphrase" {
  description = "Encrypts state and plans. Supplied by the pipeline from Key Vault."
  type        = string
  sensitive   = true
}
