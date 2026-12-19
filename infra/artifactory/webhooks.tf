# Registry events to Splunk. DE-2.3.3 and DE-2.3.4.
#
# Every push, tag, promotion, and deletion in a local Docker repository, and every
# deployment, move, copy, and deletion of a file in a local repository, such as a model
# version or its SBOM, is posted to the HTTP Event Collector on the heavy forwarders.
# Both webhooks select every local repository, so a repository added to repositories.yaml
# is covered from its creation. Each Docker event carries the image name, tag, and the
# manifest's checksum, which Splunk joins to the digest each cluster runs.
#
# Remote repositories are left out, since a cached upstream file is not a KESTREL build.
# The collector's token is a custom header, as GitLab's streams send it.

locals {
  hec_registry_url = "https://dc-splunk-hf-01.kestrel.mil:8088/services/collector/raw?sourcetype=jfrog:webhook&index=k8s"
}

resource "artifactory_docker_webhook" "registry_events" {
  key         = "kestrel-registry-events"
  description = "Every image push, tag, promotion, and deletion, to Splunk. DE-2.3.3."
  event_types = ["pushed", "deleted", "promoted"]

  criteria {
    any_local     = true
    any_remote    = false
    any_federated = false
    repo_keys     = []
  }

  handler {
    url                 = local.hec_registry_url
    custom_http_headers = { Authorization = "Splunk ${var.splunk_hec_token}" }
  }
}

resource "artifactory_artifact_webhook" "artifact_events" {
  key         = "kestrel-artifact-events"
  description = "Every file deployed, moved, copied, or deleted in a local repository, to Splunk. DE-2.3.3."
  event_types = ["deployed", "deleted", "moved", "copied"]

  criteria {
    any_local     = true
    any_remote    = false
    any_federated = false
    repo_keys     = []
  }

  handler {
    url                 = local.hec_registry_url
    custom_http_headers = { Authorization = "Splunk ${var.splunk_hec_token}" }
  }
}
