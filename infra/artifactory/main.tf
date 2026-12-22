# KESTREL's Artifactory repositories, in Platform Prod. AP-2.7.1 and AP-2.7.2.
#
# Every repository comes from repositories.yaml. Each remote fetches only from its
# ecosystem's approved upstream, excludes KESTREL's reserved names, fails the build when
# the upstream cannot be reached, and is indexed by Xray. Each local repository takes
# priority resolution, and each virtual repository lists the local before the remote.

locals {
  spec = yamldecode(file("${path.module}/repositories.yaml"))
  eco  = local.spec.ecosystems
}

# Go. The virtual follows no go-import redirect, so modules come only from the proxy.
resource "artifactory_local_go_repository" "kestrel" {
  key                 = local.eco.go.local
  priority_resolution = true
  xray_index          = true
}

resource "artifactory_remote_go_repository" "upstream" {
  key                          = local.eco.go.remote
  url                          = local.eco.go.upstream
  vcs_git_provider             = "ARTIFACTORY"
  excludes_pattern             = local.eco.go.excludes
  hard_fail                    = true
  store_artifacts_locally      = true
  block_mismatching_mime_types = true
  xray_index                   = true
}

resource "artifactory_virtual_go_repository" "builds" {
  key                           = local.eco.go.virtual
  repositories                  = [artifactory_local_go_repository.kestrel.key, artifactory_remote_go_repository.upstream.key]
  external_dependencies_enabled = false
}

# Python
resource "artifactory_local_pypi_repository" "kestrel" {
  key                 = local.eco.python.local
  priority_resolution = true
  xray_index          = true
}

resource "artifactory_remote_pypi_repository" "upstream" {
  key                          = local.eco.python.remote
  url                          = local.eco.python.upstream
  pypi_registry_url            = local.eco.python.registry_url
  excludes_pattern             = local.eco.python.excludes
  hard_fail                    = true
  store_artifacts_locally      = true
  block_mismatching_mime_types = true
  xray_index                   = true
}

resource "artifactory_virtual_pypi_repository" "builds" {
  key          = local.eco.python.virtual
  repositories = [artifactory_local_pypi_repository.kestrel.key, artifactory_remote_pypi_repository.upstream.key]
}

# npm
resource "artifactory_local_npm_repository" "kestrel" {
  key                 = local.eco.npm.local
  priority_resolution = true
  xray_index          = true
}

resource "artifactory_remote_npm_repository" "upstream" {
  key                          = local.eco.npm.remote
  url                          = local.eco.npm.upstream
  excludes_pattern             = local.eco.npm.excludes
  hard_fail                    = true
  store_artifacts_locally      = true
  block_mismatching_mime_types = true
  xray_index                   = true
}

resource "artifactory_virtual_npm_repository" "builds" {
  key          = local.eco.npm.virtual
  repositories = [artifactory_local_npm_repository.kestrel.key, artifactory_remote_npm_repository.upstream.key]
}

# Maven. A downloaded artifact whose checksum is missing or does not match the one Maven
# Central publishes is refused rather than cached.
resource "artifactory_local_maven_repository" "kestrel" {
  key                 = local.eco.maven.local
  priority_resolution = true
  xray_index          = true
}

resource "artifactory_remote_maven_repository" "upstream" {
  key                              = local.eco.maven.remote
  url                              = local.eco.maven.upstream
  excludes_pattern                 = local.eco.maven.excludes
  remote_repo_checksum_policy_type = "fail"
  reject_invalid_jars              = true
  hard_fail                        = true
  store_artifacts_locally          = true
  block_mismatching_mime_types     = true
  xray_index                       = true
}

resource "artifactory_virtual_maven_repository" "builds" {
  key          = local.eco.maven.virtual
  repositories = [artifactory_local_maven_repository.kestrel.key, artifactory_remote_maven_repository.upstream.key]
}

# Cargo, which has no virtual repository type.
resource "artifactory_local_cargo_repository" "kestrel" {
  key                 = local.eco.cargo.local
  enable_sparse_index = true
  priority_resolution = true
  xray_index          = true
}

resource "artifactory_remote_cargo_repository" "upstream" {
  key                          = local.eco.cargo.remote
  url                          = local.eco.cargo.upstream
  git_registry_url             = local.eco.cargo.upstream
  enable_sparse_index          = true
  excludes_pattern             = local.eco.cargo.excludes
  hard_fail                    = true
  store_artifacts_locally      = true
  block_mismatching_mime_types = true
  xray_index                   = true
}

# The malware quarantine, AP-2.6.2. No virtual repository lists it, Xray does not index
# its samples, and archives are not browsable in the UI. Read access for the Security
# Team alone is set in the instance's permission targets, which this root does not manage.
resource "artifactory_local_generic_repository" "quarantine" {
  key                      = local.spec.quarantine.key
  description              = "Malware samples the pipeline's ClamAV scans flagged, kept for analysis"
  xray_index               = false
  archive_browsing_enabled = false
}

# Container images. KESTREL's images live only in the local repository.
resource "artifactory_local_docker_v2_repository" "platform" {
  key        = local.spec.images.local
  xray_index = true
}

# The model registry, which holds trained models as OCI artifacts. AI-6.7.1 and AI-9.6.1.
resource "artifactory_local_docker_v2_repository" "models" {
  key        = local.spec.models.local
  xray_index = true
}

resource "artifactory_remote_docker_repository" "upstream" {
  for_each = local.spec.images.remotes

  key                          = each.key
  url                          = each.value.upstream
  includes_pattern             = join(",", [for p in each.value.paths : "${p}**"])
  hard_fail                    = true
  store_artifacts_locally      = true
  block_mismatching_mime_types = true
  xray_index                   = true
  username                     = each.key == "ironbank" ? var.ironbank_username : null
  password                     = each.key == "ironbank" ? var.ironbank_token : null
}
