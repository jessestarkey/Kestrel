# Tests for KESTREL's Artifactory repositories, against a mock provider so they need no
# instance. Run from infra/artifactory: tofu test

mock_provider "artifactory" {}

variables {
  ironbank_username = "test-only"
  ironbank_token    = "test-only"
  state_passphrase  = "test-only-passphrase"
}

run "every_remote_excludes_kestrel_names_and_fails_closed" {
  command = plan

  assert {
    condition = alltrue([
      strcontains(artifactory_remote_go_repository.upstream.excludes_pattern, "kestrel.mil/"),
      strcontains(artifactory_remote_pypi_repository.upstream.excludes_pattern, "kestrel-"),
      strcontains(artifactory_remote_npm_repository.upstream.excludes_pattern, "@kestrel/"),
      strcontains(artifactory_remote_maven_repository.upstream.excludes_pattern, "mil/kestrel/"),
      strcontains(artifactory_remote_cargo_repository.upstream.excludes_pattern, "kestrel-"),
    ])
    error_message = "Every package remote excludes KESTREL's reserved names."
  }
  assert {
    condition = alltrue([
      artifactory_remote_go_repository.upstream.hard_fail,
      artifactory_remote_pypi_repository.upstream.hard_fail,
      artifactory_remote_npm_repository.upstream.hard_fail,
      artifactory_remote_maven_repository.upstream.hard_fail,
      artifactory_remote_cargo_repository.upstream.hard_fail,
    ])
    error_message = "A remote that cannot reach its upstream fails the build."
  }
}

run "every_local_takes_priority_and_comes_first" {
  command = plan

  assert {
    condition = alltrue([
      artifactory_local_go_repository.kestrel.priority_resolution,
      artifactory_local_pypi_repository.kestrel.priority_resolution,
      artifactory_local_npm_repository.kestrel.priority_resolution,
      artifactory_local_maven_repository.kestrel.priority_resolution,
      artifactory_local_cargo_repository.kestrel.priority_resolution,
    ])
    error_message = "Every local repository takes priority resolution."
  }
  assert {
    condition = alltrue([
      artifactory_virtual_go_repository.builds.repositories[0] == artifactory_local_go_repository.kestrel.key,
      artifactory_virtual_pypi_repository.builds.repositories[0] == artifactory_local_pypi_repository.kestrel.key,
      artifactory_virtual_npm_repository.builds.repositories[0] == artifactory_local_npm_repository.kestrel.key,
      artifactory_virtual_maven_repository.builds.repositories[0] == artifactory_local_maven_repository.kestrel.key,
    ])
    error_message = "Every virtual repository lists the local before the remote."
  }
  assert {
    condition     = artifactory_virtual_go_repository.builds.external_dependencies_enabled == false
    error_message = "Go resolution follows no go-import redirect outside the proxy."
  }
}

run "image_remotes_serve_only_their_namespaces" {
  command = plan

  assert {
    condition     = artifactory_remote_docker_repository.upstream["dockerhub"].includes_pattern == "openpolicyagent/**,curlimages/**,atlassian/**,clamav/**,aquasec/**"
    error_message = "Docker Hub supplies only the projects KESTREL names."
  }
  assert {
    condition     = alltrue([for r in artifactory_remote_docker_repository.upstream : r.includes_pattern != null && r.includes_pattern != ""])
    error_message = "Every image remote is limited to its namespaces."
  }
}

run "maven_refuses_bad_checksums_and_everything_is_scanned" {
  command = plan

  assert {
    condition     = artifactory_remote_maven_repository.upstream.remote_repo_checksum_policy_type == "fail"
    error_message = "Maven artifacts with a missing or mismatched checksum are refused."
  }
  assert {
    condition = alltrue(concat(
      [for r in artifactory_remote_docker_repository.upstream : r.xray_index],
      [artifactory_remote_go_repository.upstream.xray_index, artifactory_remote_pypi_repository.upstream.xray_index, artifactory_remote_npm_repository.upstream.xray_index,
        artifactory_remote_maven_repository.upstream.xray_index, artifactory_remote_cargo_repository.upstream.xray_index,
      artifactory_local_docker_v2_repository.platform.xray_index],
    ))
    error_message = "Xray indexes every repository."
  }
}

run "the_quarantine_is_out_of_every_build_path" {
  command = plan

  assert {
    condition = alltrue([for v in [
      artifactory_virtual_go_repository.builds.repositories,
      artifactory_virtual_pypi_repository.builds.repositories,
      artifactory_virtual_npm_repository.builds.repositories,
      artifactory_virtual_maven_repository.builds.repositories,
    ] : !contains(v, artifactory_local_generic_repository.quarantine.key)])
    error_message = "No virtual repository resolves from the malware quarantine."
  }
  assert {
    condition     = artifactory_local_generic_repository.quarantine.archive_browsing_enabled == false && artifactory_local_generic_repository.quarantine.xray_index == false
    error_message = "Quarantined samples are neither browsable nor indexed."
  }
}
