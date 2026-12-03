terraform {
  required_version = ">= 1.8.0"

  required_providers {
    artifactory = {
      source  = "jfrog/artifactory"
      version = "~> 12.11"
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

# The pipeline supplies an access token for Artifactory's administration API in
# JFROG_ACCESS_TOKEN.
provider "artifactory" {
  url = var.artifactory_url
}
