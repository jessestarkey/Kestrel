# Recurring access reviews, one per scope group of each campaign ../access-reviews.yaml
# runs in Entra ID. ID-1.9.3 and ID-1.9.6, under AMP Section 6.
#
# The azuread provider has no access review resource, so each definition is posted to
# Microsoft Graph. A group synchronized from Active Directory cannot take a decision from
# Entra ID, so only the cloud groups apply their own results. IT Operations removes the
# rest in Active Directory, and access_reviews.py verifies each removal.

variable "review_groups" {
  description = "Object ID of each reviewer group ../access-reviews.yaml names, synchronized from Active Directory. ID-1.9.2."
  type        = map(string)
  default     = {}
}

variable "review_scope_groups" {
  description = "Object ID of each bundle group an access review covers that no other variable holds, synchronized from Active Directory. ID-1.9.1."
  type        = map(string)
  default     = {}
}

locals {
  reviews = yamldecode(file("${path.module}/../access-reviews.yaml"))
  # Every variable a scope group may name, each value as a list of object IDs.
  review_sources = {
    admin_groups        = { for k, g in azuread_group.admins : k => [g.object_id] }
    tier_account_groups = { for k, v in var.tier_account_groups : k => [v] }
    sign_in_groups      = { for k, v in var.sign_in_groups : k => [v] }
    sso_bundle_groups   = var.sso_bundle_groups
    review_scope_groups = { for k, v in var.review_scope_groups : k => [v] }
  }
  review_months = { quarterly = 3, semiannual = 6 }
  # One definition per group, keyed by campaign, scope key, and position in the list.
  review_definitions = merge([
    for c in local.reviews.campaigns : merge([
      for s in try(c.scope, []) : {
        for i, id in local.review_sources[s.var][s.key] : "${c.id}|${s.key}|${i}" => {
          campaign  = c
          scope_key = s.key
          group_id  = id
          reviewers = s.reviewers
          cloud     = try(s.cloud, false)
          label     = length(local.review_sources[s.var][s.key]) > 1 ? "${s.key} ${i + 1}" : s.key
        }
      }
    ]...) if c.run_by == "entra" && try(c.phase, 2) <= 2
  ]...)
}

resource "msgraph_resource" "access_review" {
  for_each = local.review_definitions
  url      = "identityGovernance/accessReviews/definitions"

  body = {
    displayName = "KESTREL ${each.value.campaign.campaign} review: ${each.value.label}"
    # escalate-access-reviews.yml reads the campaign and the first reviewer group from here.
    descriptionForAdmins    = "AMP Section 6. campaign=${each.value.campaign.id} reviewers=${each.value.reviewers[0]}"
    descriptionForReviewers = "Confirm that each member still needs this access and holds the right role. Approve only with a justification. Anyone you do not confirm within ${local.reviews.defaults.duration_days} days loses the access."
    scope = {
      "@odata.type" = "#microsoft.graph.accessReviewQueryScope"
      query         = "/groups/${each.value.group_id}/transitiveMembers"
      queryType     = "MicrosoftGraph"
    }
    reviewers = [for r in each.value.reviewers : {
      query     = "/groups/${var.review_groups[r]}/transitiveMembers"
      queryType = "MicrosoftGraph"
    }]
    fallbackReviewers = [{
      query     = "/groups/${var.review_groups[local.reviews.defaults.fallback_reviewer]}/transitiveMembers"
      queryType = "MicrosoftGraph"
    }]
    settings = {
      mailNotificationsEnabled             = true
      reminderNotificationsEnabled         = true
      justificationRequiredOnApproval      = local.reviews.defaults.justification_required_on_approval
      defaultDecisionEnabled               = true
      defaultDecision                      = local.reviews.defaults.on_no_decision
      instanceDurationInDays               = local.reviews.defaults.duration_days
      recommendationsEnabled               = local.reviews.defaults.recommendations
      decisionHistoriesForReviewersEnabled = local.reviews.defaults.decision_history
      # Entra ID can remove a member only from a cloud group.
      autoApplyDecisionsEnabled = each.value.cloud
      recurrence = {
        pattern = {
          type       = "absoluteMonthly"
          interval   = local.review_months[each.value.campaign.cadence]
          dayOfMonth = tonumber(formatdate("D", each.value.campaign.first))
        }
        range = {
          type = "noEnd"
          # yamldecode reads the register's date as a timestamp.
          startDate = formatdate("YYYY-MM-DD", each.value.campaign.first)
        }
      }
    }
  }
}

output "access_review_definitions" {
  description = "Each access review's key, for access_reviews.py to match instances to campaigns."
  value       = { for k, r in msgraph_resource.access_review : k => r.id }
}
