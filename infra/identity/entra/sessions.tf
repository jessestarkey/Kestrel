# Session and token lifetimes. ID-2.6.5, from ../sessions.yaml, under AMP Section 7.
#
# The sign-in frequency sits on each population's policy in authentication.tf. This file
# sets the two organization-wide policies the azuread provider does not manage: the
# access token lifetime, and the idle timeout of Microsoft 365's web apps.

locals {
  sessions = yamldecode(file("${path.module}/../sessions.yaml"))
  # Graph takes a duration as hh:mm:ss.
  access_token_lifetime = format("%02d:%02d:00", floor(local.sessions.access_token_minutes / 60), local.sessions.access_token_minutes % 60)
  web_idle_timeout      = format("%02d:%02d:00", floor(local.sessions.m365_web_idle_minutes / 60), local.sessions.m365_web_idle_minutes % 60)
}

# Entra ID otherwise issues access tokens for a random 60 to 90 minutes.
resource "msgraph_resource" "token_lifetime" {
  url = "policies/tokenLifetimePolicies"
  body = {
    displayName           = "KESTREL access token lifetime"
    isOrganizationDefault = true
    definition = [jsonencode({
      TokenLifetimePolicy = {
        Version             = 1
        AccessTokenLifetime = local.access_token_lifetime
      }
    })]
  }
}

# Signs a user out of Microsoft 365's web apps after the idle limit. It applies to the
# whole organization and cannot be scoped.
resource "msgraph_resource" "web_idle_timeout" {
  url = "policies/activityBasedTimeoutPolicies"
  body = {
    displayName           = "KESTREL web session idle timeout"
    isOrganizationDefault = true
    definition = [jsonencode({
      ActivityBasedTimeoutPolicy = {
        Version = 1
        ApplicationPolicies = [{
          ApplicationId         = "default"
          WebSessionIdleTimeout = local.web_idle_timeout
        }]
      }
    })]
  }
}
