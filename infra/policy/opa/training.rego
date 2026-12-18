# The training platform's baseline, on top of the rules every infrastructure module meets.
# AI-4.8.1 and AI-4.8.2, under AISP Section 6. Each message opens with its rule's ID in
# infra/pipeline/training.yaml, which records the rules that have no generic equivalent.
package main

import rego.v1

# TR-01 to TR-04. A compute cluster joins its subnet with no public node address, no
# public SSH, and no key-based access, and runs under a user-assigned identity that
# training-credentials.yaml names, so its jobs hold no stored secret.
deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_cluster"
	object.get(after(r), "node_public_ip_enabled", true) != false
	msg := sprintf("TR-01 %s: training nodes must have no public IP address", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_cluster"
	object.get(after(r), "local_auth_enabled", true) != false
	msg := sprintf("TR-02 %s: local authentication must be off, so jobs authenticate only with the cluster's identity", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_cluster"
	some bad in [object.get(after(r), "ssh_public_access_enabled", false) != false, object.get(after(r), "subnet_resource_id", "") == ""]
	bad
	msg := sprintf("TR-03 %s: the cluster must be injected into the training subnet with public SSH off", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_cluster"
	not user_assigned(object.get(after(r), "identity", []))
	msg := sprintf("TR-04 %s: the cluster must run under a user-assigned training identity", [r.address])
}

user_assigned(identity) if {
	count(identity) == 1
	identity[0].type == "UserAssigned"
	count(object.get(identity[0], "identity_ids", [])) > 0
}

# TR-05. Notebooks run only in the experimentation workspaces, so the training platform
# exposes no notebook endpoint of its own.
deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_instance"
	msg := sprintf("TR-05 %s: compute instances are not allowed, since notebooks run in the experimentation workspaces", [r.address])
}

# TR-06. No dataset or checkpoint store allows anonymous reads, at the account or the
# container. The account rule reads the segment tag, so it holds the ML spokes' stores.
deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_account"
	startswith(object.get(object.get(after(r), "tags", {}), "segment", ""), "ML ")
	object.get(after(r), "allow_nested_items_to_be_public", true) != false
	msg := sprintf("TR-06 %s: blob public access must be off", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_container"
	object.get(after(r), "container_access_type", "private") != "private"
	msg := sprintf("TR-06 %s: the container must be private", [r.address])
}

# TR-07. A training identity reads the containers its runs declare, never a whole store,
# so a data role is granted on a container and never on the account or anything above it.
corpus_roles := {"Storage Blob Data Reader", "Storage Blob Data Contributor", "Storage Blob Data Owner"}

deny contains msg if {
	some r in changed
	r.type == "azurerm_role_assignment"
	object.get(after(r), "role_definition_name", "") in corpus_roles
	scope := object.get(after(r), "scope", "")
	is_string(scope)
	not contains(lower(scope), "/blobservices/default/containers/")
	msg := sprintf("TR-07 %s: a blob data role must be scoped to one container, not the whole store", [r.address])
}

# TR-08. An AKS node pool of accelerator sizes carries the accelerator taint, so only pods
# that tolerate it, in the namespaces the admission rule allows, land on it.
deny contains msg if {
	some r in changed
	r.type == "azurerm_kubernetes_cluster_node_pool"
	regex.match(`^Standard_N`, object.get(after(r), "vm_size", ""))
	not "kestrel.mil/accelerator=true:NoSchedule" in object.get(after(r), "node_taints", [])
	msg := sprintf("TR-08 %s: an accelerator node pool must carry the kestrel.mil/accelerator taint", [r.address])
}

# TR-10. A compute cluster keeps no idle node: it scales to zero within two minutes of
# its last job, so Azure deallocates each node and its temporary disk and device memory
# go with it. AI-4.1.2, beside the wipe the training entry point makes on each node.
deny contains msg if {
	some r in changed
	r.type == "azurerm_machine_learning_compute_cluster"
	not scales_to_zero(object.get(after(r), "scale_settings", []))
	msg := sprintf("TR-10 %s: the cluster must scale to zero nodes within PT2M of its last job", [r.address])
}

scales_to_zero(settings) if {
	count(settings) == 1
	object.get(settings[0], "min_node_count", 1) == 0
	duration_seconds(object.get(settings[0], "scale_down_nodes_after_idle_duration", "")) <= 120
}

# An ISO 8601 duration of minutes and seconds, such as PT2M or PT90S. Anything longer or
# unparsable is too long.
duration_seconds(d) := s if {
	m := regex.find_all_string_submatch_n(`^PT(?:([0-9]+)M)?(?:([0-9]+)S)?$`, d, 1)
	count(m) == 1
	d != "PT"
	s := (part(m[0][1]) * 60) + part(m[0][2])
} else := 999999

part(x) := 0 if x == ""

part(x) := to_number(x) if x != ""
