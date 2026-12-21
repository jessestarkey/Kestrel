# Session and token lifetimes, and token protection. ID-2.6.5 and ID-2.6.6, from
# ../sessions.yaml, under AMP Section 7.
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

# Token protection on KESTREL's own Windows devices. ID-2.6.6, under AMP Section 7.
#
# The policy accepts only device-bound sign-in session tokens from the privileged access
# workstations and the VDI session hosts, for the applications token protection supports
# there. The azuread provider cannot set this session control, and Graph offers it only
# in beta, so the policy is posted to Graph like the lifetime policies above.
resource "msgraph_resource" "token_protection" {
  url         = "identity/conditionalAccess/policies"
  api_version = "beta"

  body = {
    displayName = local.sessions.token_binding.policy
    state       = var.policy_state
    conditions = {
      clientAppTypes = ["mobileAppsAndDesktopClients"]
      applications = {
        includeApplications = [for a in local.sessions.token_binding.applications : a.app_id]
      }
      users = {
        includeUsers  = ["All"]
        excludeGroups = [local.break_glass_id]
      }
      platforms = {
        includePlatforms = ["windows"]
      }
      devices = {
        deviceFilter = {
          mode = "include"
          rule = local.sessions.token_binding.devices
        }
      }
    }
    sessionControls = {
      secureSignInSession = { isEnabled = true }
    }
  }
}
