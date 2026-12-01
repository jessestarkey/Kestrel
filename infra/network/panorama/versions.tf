terraform {
  required_version = ">= 1.8.0"

  required_providers {
    panos = {
      source  = "PaloAltoNetworks/panos"
      version = "~> 2.0"
    }
  }

  # State lives in Platform Prod's storage. The pipeline supplies the account and key
  # with -backend-config.
  backend "azurerm" {}

  # OpenTofu encrypts state and plans client-side before they reach the backend.
  encryption {
    key_provider "pbkdf2" "state" {
      passphrase = var.state_passphrase
    }
    method "aes_gcm" "state" {
      keys = key_provider.pbkdf2.state
    }
    state {
      method   = method.aes_gcm.state
      enforced = true
    }
    plan {
      method   = method.aes_gcm.state
      enforced = true
    }
  }
}
