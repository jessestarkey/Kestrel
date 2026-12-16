# Tests for the network policy gate. Each case is a release beside one approved
# namespace, and each refusal is proved on its own. AP-2.17.1.
package network_test

import rego.v1

import data.network

ns_doc := {"path": "infra/kubernetes/namespaces/mt1-prod/analyst-portal.yaml", "contents": {
	"apiVersion": "v1", "kind": "Namespace",
	"metadata": {"name": "analyst-portal"},
}}

deny_all := {"path": "infra/kubernetes/namespaces/mt1-prod/analyst-portal.yaml", "contents": {
	"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
	"metadata": {"name": "default-deny", "namespace": "analyst-portal"},
	"spec": {"podSelector": {}, "policyTypes": ["Ingress", "Egress"]},
}}

to_assistant_spec := {
	"podSelector": {}, "policyTypes": ["Egress"],
	"egress": [{"to": [{"namespaceSelector": {"matchLabels": {"kubernetes.io/metadata.name": "llm-assistant"}}}], "ports": [{"protocol": "TCP", "port": 8080}]}],
}

to_assistant := {"path": "infra/kubernetes/namespaces/mt1-prod/analyst-portal.yaml", "contents": {
	"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
	"metadata": {"name": "allow-to-llm-assistant", "namespace": "analyst-portal"},
	"spec": to_assistant_spec,
}}

deployment(ns) := {"path": "deploy/portal.yaml", "contents": {
	"apiVersion": "apps/v1", "kind": "Deployment",
	"metadata": {"name": "portal", "namespace": ns},
}}

approved_docs := [ns_doc, deny_all, to_assistant]

test_a_workload_in_an_approved_namespace_passes if {
	count(network.deny) == 0 with input as array.concat(approved_docs, [deployment("analyst-portal")])
}

test_a_release_repeating_an_approved_policy_passes if {
	same := {"path": "deploy/netpol.yaml", "contents": to_assistant.contents}
	count(network.deny) == 0 with input as array.concat(approved_docs, [deployment("analyst-portal"), same])
}

test_a_namespace_with_no_default_deny_is_refused if {
	network.deny["Deployment portal: namespace analyst-portal has no approved default-deny network policy"] with input as [ns_doc, to_assistant, deployment("analyst-portal")]
}

test_a_namespace_outside_the_flow_map_is_refused if {
	network.deny["Deployment portal: namespace scratch has no approved default-deny network policy"] with input as array.concat(approved_docs, [deployment("scratch")])
}

test_a_default_deny_that_allows_something_does_not_count if {
	loose := {"path": deny_all.path, "contents": object.union(deny_all.contents, {"spec": {"podSelector": {}, "policyTypes": ["Ingress", "Egress"], "ingress": [{}]}})}
	network.deny["Deployment portal: namespace analyst-portal has no approved default-deny network policy"] with input as [ns_doc, loose, deployment("analyst-portal")]
}

test_a_default_deny_in_the_release_alone_does_not_count if {
	own := {"path": "deploy/deny.yaml", "contents": deny_all.contents}
	network.deny["Deployment portal: namespace analyst-portal has no approved default-deny network policy"] with input as [ns_doc, to_assistant, own, deployment("analyst-portal")]
}

test_a_workload_with_no_namespace_is_refused if {
	bare := {"path": "deploy/job.yaml", "contents": {"apiVersion": "batch/v1", "kind": "Job", "metadata": {"name": "load"}}}
	network.deny["Job load: names no namespace, so its network policy cannot be checked"] with input as array.concat(approved_docs, [bare])
}

test_a_new_policy_is_refused if {
	extra := {"path": "deploy/netpol.yaml", "contents": {
		"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy",
		"metadata": {"name": "allow-to-internet", "namespace": "analyst-portal"},
		"spec": {"podSelector": {}, "policyTypes": ["Egress"], "egress": [{"to": [{"ipBlock": {"cidr": "0.0.0.0/0"}}]}]},
	}}
	network.deny["NetworkPolicy analyst-portal/allow-to-internet: not in the approved flow map"] with input as array.concat(approved_docs, [deployment("analyst-portal"), extra])
}

test_a_loosened_policy_under_an_approved_name_is_refused if {
	wider := {"path": "deploy/netpol.yaml", "contents": object.union(to_assistant.contents, {"spec": {"podSelector": {}, "policyTypes": ["Egress"], "egress": [{}]}})}
	network.deny["NetworkPolicy analyst-portal/allow-to-llm-assistant: differs from the approved flow map"] with input as array.concat(approved_docs, [deployment("analyst-portal"), wider])
}

test_a_cilium_policy_is_refused if {
	cnp := {"path": "deploy/cnp.yaml", "contents": {"apiVersion": "cilium.io/v2", "kind": "CiliumNetworkPolicy", "metadata": {"name": "open", "namespace": "analyst-portal"}}}
	network.deny["CiliumNetworkPolicy open: only the platform's generated namespace files define this kind"] with input as array.concat(approved_docs, [deployment("analyst-portal"), cnp])
}

test_a_namespace_in_the_release_is_refused if {
	own := {"path": "deploy/ns.yaml", "contents": ns_doc.contents}
	network.deny["Namespace analyst-portal: only the platform's generated namespace files define this kind"] with input as array.concat(approved_docs, [deployment("analyst-portal"), own])
}
