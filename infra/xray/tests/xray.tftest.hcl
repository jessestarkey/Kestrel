# Tests for KESTREL's Xray policies, against a mock provider so they need no instance.
# Run from infra/xray: tofu test

mock_provider "xray" {}

variables {
  xray_access_token = "test-only"
  state_passphrase  = "test-only-passphrase"
}

run "only_accepted_licenses_pass_and_unknown_fails" {
  command = plan

  assert {
    condition     = contains(xray_license_policy.licenses.rule[0].criteria[0].allowed_licenses, "Apache-2.0") && !contains(xray_license_policy.licenses.rule[0].criteria[0].allowed_licenses, "AGPL-3.0-only")
    error_message = "Only the licenses counsel accepted are allowed."
  }
  assert {
    condition     = xray_license_policy.licenses.rule[0].criteria[0].allow_unknown == false
    error_message = "A component with no license or an unknown one fails."
  }
}

run "every_policy_fails_the_merge_request" {
  command = plan

  assert {
    condition = alltrue([
      xray_license_policy.licenses.rule[0].actions[0].fail_pull_request,
      xray_security_policy.vulnerabilities.rule[0].actions[0].fail_pull_request,
      xray_security_policy.vulnerabilities.rule[1].actions[0].fail_pull_request,
      xray_operational_risk_policy.maintenance.rule[0].actions[0].fail_pull_request,
    ])
    error_message = "Every rule fails the merge request."
  }
  assert {
    condition     = xray_security_policy.vulnerabilities.rule[1].criteria[0].malicious_package && xray_security_policy.vulnerabilities.rule[1].actions[0].block_download[0].active
    error_message = "A malicious package fails review and cannot be downloaded."
  }
}

run "the_watch_covers_every_package_repository" {
  command = plan

  assert {
    condition     = length(xray_watch.dependency_review.watch_resource) == 10
    error_message = "The watch covers the local and remote repository of all five ecosystems."
  }
}

run "every_image_repository_is_rescanned" {
  command = plan

  assert {
    condition     = length(xray_watch.images.watch_resource) == 6
    error_message = "The image watch covers the platform repository and all five image remotes."
  }
}
