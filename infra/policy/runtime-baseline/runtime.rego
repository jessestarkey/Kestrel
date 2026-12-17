# The manifest half of the pre-deployment runtime baseline check. AP-4.4.2.
#
# Conftest runs this in combine mode over a release as composed for stage, after every
# overlay has applied, beside the release's own copy of the runtime baseline. Every
# document arrives as {path, contents}, and the copy is the document whose contents hold
# release_values. The rules here are the stage settings a manifest can show: RB-01, RB-02,
# RB-03, and RB-10. The settings only a running release can show are probed by
# infra/kubernetes/runtime-baseline/probe.py. Each message starts with its setting's ID,
# so conformance.py can attribute it and apply a waiver.
package runtime

import rego.v1

workload_kinds := {"Pod", "Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob"}

client_id_annotation := "azure.workload.identity/client-id"

copies contains doc.contents if {
	some doc in input
	is_object(doc.contents)
	doc.contents.release_values
}

values := v if {
	count(copies) == 1
	some c in copies
	v := c.release_values
}

objects contains doc.contents if {
	some doc in input
	is_object(doc.contents)
	doc.contents.kind
}

pod_spec(obj) := obj.spec if obj.kind == "Pod"

pod_spec(obj) := obj.spec.template.spec if obj.kind in {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job"}

pod_spec(obj) := obj.spec.jobTemplate.spec.template.spec if obj.kind == "CronJob"

workloads contains [obj, spec] if {
	some obj in objects
	obj.kind in workload_kinds
	spec := pod_spec(obj)
}

containers(spec) := array.concat(object.get(spec, "containers", []), object.get(spec, "initContainers", []))

name_of(obj) := sprintf("%s/%s", [obj.kind, obj.metadata.name])

service_account(spec) := object.get(spec, "serviceAccountName", "default")

deny contains "release: the release's copy of the runtime baseline, with its release_values, is missing or not unique" if {
	count(copies) != 1
}

# RB-01: each service runs under its own service account, annotated with the client ID
# the release registers for it.
deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	service_account(spec) == "default"
	msg := sprintf("RB-01: %s runs under the default service account", [name_of(obj)])
}

deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	sa := service_account(spec)
	sa != "default"
	registered := {w.client_id | some w in object.get(values, "workload_identities", []); w.service_account == sa}
	count(registered) == 0
	msg := sprintf("RB-01: %s runs as %s, which release_values.workload_identities does not register", [name_of(obj), sa])
}

deny contains msg if {
	some sa in objects
	sa.kind == "ServiceAccount"
	some w in object.get(values, "workload_identities", [])
	w.service_account == sa.metadata.name
	object.get(object.get(sa.metadata, "annotations", {}), client_id_annotation, "") != w.client_id
	msg := sprintf("RB-01: ServiceAccount/%s does not carry its registered client ID", [sa.metadata.name])
}

# RB-02: no secret is mounted into a pod or set in its environment. Keys and secrets are
# read from Key Vault at run time through the workload identity (APR-023).
deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	some c in containers(spec)
	some e in object.get(c, "env", [])
	e.valueFrom.secretKeyRef
	msg := sprintf("RB-02: %s sets %s from a Kubernetes secret", [name_of(obj), e.name])
}

deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	some c in containers(spec)
	some e in object.get(c, "envFrom", [])
	e.secretRef
	msg := sprintf("RB-02: %s loads its environment from a Kubernetes secret", [name_of(obj)])
}

deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	some v in object.get(spec, "volumes", [])
	v.secret
	msg := sprintf("RB-02: %s mounts the secret volume %s", [name_of(obj), v.name])
}

deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	some v in object.get(spec, "volumes", [])
	v.csi.driver == "secrets-store.csi.k8s.io"
	msg := sprintf("RB-02: %s mounts vault secrets as files in volume %s", [name_of(obj), v.name])
}

# RB-03: no Kubernetes API token unless the release says the service calls the API.
deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	object.get(spec, "automountServiceAccountToken", true) != false
	not service_account(spec) in {s | some s in object.get(values, "kubernetes_api", [])}
	msg := sprintf("RB-03: %s mounts a Kubernetes API token it does not need", [name_of(obj)])
}

# RB-10: only the interfaces the threat model lists, and nothing on the host's network.
deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	object.get(spec, "hostNetwork", false) == true
	msg := sprintf("RB-10: %s uses the host's network", [name_of(obj)])
}

deny contains msg if {
	some w in workloads
	obj := w[0]
	spec := w[1]
	some c in containers(spec)
	some p in object.get(c, "ports", [])
	p.hostPort
	msg := sprintf("RB-10: %s binds host port %v", [name_of(obj), p.hostPort])
}

listed(service, port, protocol) if {
	some i in object.get(values, "interfaces", [])
	i.service == service
	i.port == port
	object.get(i, "protocol", "TCP") == protocol
}

deny contains msg if {
	some svc in objects
	svc.kind == "Service"
	some p in object.get(svc.spec, "ports", [])
	protocol := object.get(p, "protocol", "TCP")
	not listed(svc.metadata.name, p.port, protocol)
	msg := sprintf("RB-10: Service/%s exposes %v/%s, which release_values.interfaces does not list", [svc.metadata.name, p.port, protocol])
}
