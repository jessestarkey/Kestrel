# Xray's dependency review policies and the watch that applies them. AP-2.8.1 to AP-2.8.3.
#
# The policies come from infra/policy/dependencies/criteria.yaml, and the watch covers
# every package repository in infra/artifactory/repositories.yaml. The merge request
# job in infra/pipeline/templates/dependency-review.gitlab-ci.yml runs `jf audit` against
# the watch, so a dependency that breaks a license or vulnerability policy fails the
# merge request. Operational risk violations show on the watch, and the Security Team
# reviewer of the manifest change sees them before approving.

locals {
  criteria = yamldecode(file("${path.module}/../policy/dependencies/criteria.yaml"))
  eco      = yamldecode(file("${path.module}/../artifactory/repositories.yaml")).ecosystems
  prov     = { for c in local.criteria.provenance : c.id => c }
  images   = yamldecode(file("${path.module}/../artifactory/repositories.yaml")).images
  image_repos = merge(
    { (local.images.local) = "local" },
    { for k, _ in local.images.remotes : k => "remote" },
  )
  repos = merge(
    { for k, e in local.eco : e.local => "local" },
    { for k, e in local.eco : e.remote => "remote" },
  )
}

resource "xray_license_policy" "licenses" {
  name        = "kestrel-licenses"
  description = "Only the licenses program counsel accepted, under the ASP's Section 3"
  type        = "license"

  rule {
    name     = "accepted-licenses-only"
    priority = 1

    criteria {
      allowed_licenses = local.criteria.licenses.accepted
      allow_unknown    = local.criteria.licenses.unknown != "refused"
    }

    actions {
      fail_build        = true
      fail_pull_request = true
      block_download {
        active    = false
        unscanned = false
      }
    }
  }
}

resource "xray_security_policy" "vulnerabilities" {
  name        = "kestrel-vulnerabilities"
  description = "No High or Critical known vulnerability, and no malicious package"
  type        = "security"

  rule {
    name     = "high-and-critical"
    priority = 1

    criteria {
      min_severity = "High"
    }

    actions {
      fail_build        = true
      fail_pull_request = true
      block_download {
        active    = false
        unscanned = false
      }
    }
  }

  rule {
    name     = "malicious"
    priority = 2

    criteria {
      malicious_package = true
    }

    actions {
      fail_build        = true
      fail_pull_request = true
      block_download {
        active    = true
        unscanned = false
      }
    }
  }
}

resource "xray_operational_risk_policy" "maintenance" {
  name        = "kestrel-maintenance"
  description = "Too few committers in the last year, or end of life"
  type        = "operational_risk"

  rule {
    name     = "unmaintained"
    priority = 1

    criteria {
      op_risk_custom {
        committers_less_than = local.prov["committers"].value
        is_eol               = true
        use_and_condition    = false
        risk                 = "High"
      }
    }

    actions {
      fail_build        = true
      fail_pull_request = true
      block_download {
        active    = false
        unscanned = false
      }
    }
  }
}

resource "xray_watch" "dependency_review" {
  name        = "kestrel-dependency-review"
  description = "Every package repository builds resolve from"
  active      = true

  dynamic "watch_resource" {
    for_each = local.repos
    content {
      type       = "repository"
      bin_mgr_id = "default"
      name       = watch_resource.key
      repo_type  = watch_resource.value
    }
  }

  assigned_policy {
    name = xray_license_policy.licenses.name
    type = "license"
  }
  assigned_policy {
    name = xray_security_policy.vulnerabilities.name
    type = "security"
  }
  assigned_policy {
    name = xray_operational_risk_policy.maintenance.name
    type = "operational_risk"
  }
}

# Every image repository, rescanned as new vulnerability data arrives. AP-2.5.1. A new
# Critical or High finding in a stored image raises a violation for the VPMP's deadlines.
resource "xray_watch" "images" {
  name        = "kestrel-images"
  description = "Every container image repository"
  active      = true

  dynamic "watch_resource" {
    for_each = local.image_repos
    content {
      type       = "repository"
      bin_mgr_id = "default"
      name       = watch_resource.key
      repo_type  = watch_resource.value
    }
  }

  assigned_policy {
    name = xray_security_policy.vulnerabilities.name
    type = "security"
  }
}
