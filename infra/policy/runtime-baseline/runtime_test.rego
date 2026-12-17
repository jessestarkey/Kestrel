# Tests for the manifest half of the runtime baseline check. Each case is a composed
# release beside its copy of the baseline, and each refusal is proved on its own. AP-4.4.2.
package runtime_test

import rego.v1

import data.runtime

copy := {"path": "deploy/runtime-baseline.yaml", "contents": {
	"version": "1.1",
	"release_values": {
		"workload_identities": [{"service_account": "portal-api", "client_id": "11111111-2222-3333-4444-555555555555"}],
		"kubernetes_api": [],
		"interfaces": [{"service": "portal-api", "port": 8443, "protocol": "TCP", "url": "https://portal-api.mt1-stage.kestrel.mil"}],
		"cors_origins": ["https://portal.mt1-stage.kestrel.mil"],
		"tls12_allowed": false,
	},
}}

sa := {"path": "rendered/sa.yaml", "contents": {
	"apiVersion": "v1", "kind": "ServiceAccount",
	"metadata": {"name": "portal-api", "annotations": {"azure.workload.identity/client-id": "11111111-2222-3333-4444-555555555555"}},
}}

pod_spec := {
	"serviceAccountName": "portal-api",
	"automountServiceAccountToken": false,
	"containers": [{"name": "api", "image": "artifactory.kestrel.mil/mt1/portal-api@sha256:abc", "ports": [{"containerPort": 8443}]}],
}

deployment(spec) := {"path": "rendered/deploy.yaml", "contents": {
	"apiVersion": "apps/v1", "kind": "Deployment",
	"metadata": {"name": "portal-api"},
	"spec": {"template": {"spec": spec}},
}}

service(port) := {"path": "rendered/svc.yaml", "contents": {
	"apiVersion": "v1", "kind": "Service",
	"metadata": {"name": "portal-api"},
	"spec": {"ports": [{"port": port, "protocol": "TCP"}]},
}}

release(spec) := [copy, sa, deployment(spec), service(8443)]

has_prefix(msgs, prefix) if {
	some m in msgs
	startswith(m, prefix)
}

test_conforming_release_passes if {
	count(runtime.deny) == 0 with input as release(pod_spec)
}

test_missing_copy if {
	has_prefix(runtime.deny, "release:") with input as [sa, deployment(pod_spec), service(8443)]
}

test_default_service_account if {
	has_prefix(runtime.deny, "RB-01:") with input as release(object.remove(pod_spec, ["serviceAccountName"]))
}

test_unregistered_service_account if {
	has_prefix(runtime.deny, "RB-01:") with input as release(object.union(pod_spec, {"serviceAccountName": "other"}))
}

test_wrong_client_id if {
	bad := {"path": "rendered/sa.yaml", "contents": {
		"apiVersion": "v1", "kind": "ServiceAccount",
		"metadata": {"name": "portal-api", "annotations": {"azure.workload.identity/client-id": "00000000-0000-0000-0000-000000000000"}},
	}}
	has_prefix(runtime.deny, "RB-01:") with input as [copy, bad, deployment(pod_spec), service(8443)]
}

test_secret_in_environment if {
	c := {"name": "api", "image": "x", "env": [{"name": "DB_PASSWORD", "valueFrom": {"secretKeyRef": {"name": "db", "key": "password"}}}]}
	has_prefix(runtime.deny, "RB-02:") with input as release(object.union(pod_spec, {"containers": [c]}))
}

test_secret_env_from if {
	c := {"name": "api", "image": "x", "envFrom": [{"secretRef": {"name": "db"}}]}
	has_prefix(runtime.deny, "RB-02:") with input as release(object.union(pod_spec, {"containers": [c]}))
}

test_secret_volume if {
	has_prefix(runtime.deny, "RB-02:") with input as release(object.union(pod_spec, {"volumes": [{"name": "creds", "secret": {"secretName": "db"}}]}))
}

test_vault_files_volume if {
	v := {"name": "kv", "csi": {"driver": "secrets-store.csi.k8s.io"}}
	has_prefix(runtime.deny, "RB-02:") with input as release(object.union(pod_spec, {"volumes": [v]}))
}

test_api_token_mounted if {
	has_prefix(runtime.deny, "RB-03:") with input as release(object.remove(pod_spec, ["automountServiceAccountToken"]))
}

test_api_token_allowed_when_listed if {
	listed := {"path": "deploy/runtime-baseline.yaml", "contents": {"release_values": object.union(copy.contents.release_values, {"kubernetes_api": ["portal-api"]})}}
	not has_prefix(runtime.deny, "RB-03:") with input as [listed, sa, deployment(object.remove(pod_spec, ["automountServiceAccountToken"])), service(8443)]
}

test_host_network if {
	has_prefix(runtime.deny, "RB-10:") with input as release(object.union(pod_spec, {"hostNetwork": true}))
}

test_host_port if {
	c := {"name": "api", "image": "x", "ports": [{"containerPort": 8443, "hostPort": 8443}]}
	has_prefix(runtime.deny, "RB-10:") with input as release(object.union(pod_spec, {"containers": [c]}))
}

test_unlisted_service_port if {
	has_prefix(runtime.deny, "RB-10:") with input as [copy, sa, deployment(pod_spec), service(9090)]
}

test_cronjob_is_read if {
	cj := {"path": "rendered/cj.yaml", "contents": {
		"apiVersion": "batch/v1", "kind": "CronJob", "metadata": {"name": "report"},
		"spec": {"jobTemplate": {"spec": {"template": {"spec": object.union(pod_spec, {"hostNetwork": true})}}}},
	}}
	has_prefix(runtime.deny, "RB-10:") with input as [copy, sa, cj, service(8443)]
}
