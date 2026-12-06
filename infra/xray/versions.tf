terraform {
  required_version = ">= 1.8.0"

  required_providers {
    xray = {
      source  = "jfrog/xray"
      version = "~> 3.1"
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

# The pipeline supplies an access token for Xray's administration API from Key Vault.
provider "xray" {
  url          = var.xray_url
  access_token = var.xray_access_token
}
