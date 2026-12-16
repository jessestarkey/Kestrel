# The pipeline's network policy gate. AP-2.17.1.
#
# Conftest runs this in combine mode over a release's manifests and the approved
# namespaces in infra/kubernetes/namespaces, which build_flows.py generates from the
# approved flow map (NE-1.5). Every document arrives as {path, contents}, and the path
# tells the two apart. A release passes only when each workload lands in an approved
# namespace that denies all traffic by default, and every network policy it carries is
# one the flow map already approved, word for word.
package network

import rego.v1

approved_prefix := "infra/kubernetes/namespaces/"

workload_kinds := {"Pod", "Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob"}

# Kinds a release may never carry, since the platform alone defines a namespace and its
# traffic. A Cilium policy would add allow rules beside the approved ones.
platform_kinds := {"Namespace", "CiliumNetworkPolicy", "CiliumClusterwideNetworkPolicy"}

approved contains doc.contents if {
	some doc in input
	startswith(doc.path, approved_prefix)
	is_object(doc.contents)
}

release contains doc.contents if {
	some doc in input
	not startswith(doc.path, approved_prefix)
	is_object(doc.contents)
	doc.contents.kind
}

namespace_of(obj) := obj.metadata.namespace

# A policy denies by default when it selects every pod, covers both directions, and
# allows nothing.
default_deny(p) if {
	object.get(p.spec, "podSelector", {}) == {}
	{"Ingress", "Egress"} == {t | some t in p.spec.policyTypes}
	count(object.get(p.spec, "ingress", [])) == 0
	count(object.get(p.spec, "egress", [])) == 0
}

denies_by_default(ns) if {
	some p in approved
	p.kind == "NetworkPolicy"
	namespace_of(p) == ns
	default_deny(p)
}

approved_policy(ns, name) := p if {
	some p in approved
	p.kind == "NetworkPolicy"
	namespace_of(p) == ns
	p.metadata.name == name
}

deny contains msg if {
	some obj in release
	workload_kinds[obj.kind]
	not obj.metadata.namespace
	msg := sprintf("%s %s: names no namespace, so its network policy cannot be checked", [obj.kind, obj.metadata.name])
}

deny contains msg if {
	some obj in release
	workload_kinds[obj.kind]
	ns := namespace_of(obj)
	not denies_by_default(ns)
	msg := sprintf("%s %s: namespace %s has no approved default-deny network policy", [obj.kind, obj.metadata.name, ns])
}

deny contains msg if {
	some obj in release
	platform_kinds[obj.kind]
	msg := sprintf("%s %s: only the platform's generated namespace files define this kind", [obj.kind, obj.metadata.name])
}

deny contains msg if {
	some obj in release
	obj.kind == "NetworkPolicy"
	not approved_policy(namespace_of(obj), obj.metadata.name)
	msg := sprintf("NetworkPolicy %s/%s: not in the approved flow map", [object.get(obj.metadata, "namespace", "(none)"), obj.metadata.name])
}

deny contains msg if {
	some obj in release
	obj.kind == "NetworkPolicy"
	p := approved_policy(namespace_of(obj), obj.metadata.name)
	p.spec != obj.spec
	msg := sprintf("NetworkPolicy %s/%s: differs from the approved flow map", [namespace_of(obj), obj.metadata.name])
}
