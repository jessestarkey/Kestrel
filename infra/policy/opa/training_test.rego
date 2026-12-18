# Tests for the training platform's baseline. Each builds a minimal plan, from the
# helpers in plan_test.rego, and checks which training rule it trips.
package main

import rego.v1

training_denies(prefix, type, values) := {m | some m in deny with input as plan(type, values); startswith(m, prefix)}

good_cluster := {
	"node_public_ip_enabled": false, "local_auth_enabled": false, "ssh_public_access_enabled": false,
	"subnet_resource_id": "/subscriptions/x/resourceGroups/rg/providers/Microsoft.Network/virtualNetworks/ml-devtest/subnets/training",
	"identity": [{"type": "UserAssigned", "identity_ids": ["/subscriptions/x/id/ml-training"]}],
	"scale_settings": [{"min_node_count": 0, "max_node_count": 4, "scale_down_nodes_after_idle_duration": "PT2M"}],
}

test_sound_cluster_allowed if {
	count(deny) == 0 with input as plan("azurerm_machine_learning_compute_cluster", good_cluster)
}

test_public_node_ip_denied if {
	count(training_denies("TR-01", "azurerm_machine_learning_compute_cluster", object.union(good_cluster, {"node_public_ip_enabled": true}))) == 1
}

test_omitted_node_ip_denied if {
	count(training_denies("TR-01", "azurerm_machine_learning_compute_cluster", object.remove(good_cluster, ["node_public_ip_enabled"]))) == 1
}

test_local_auth_denied if {
	count(training_denies("TR-02", "azurerm_machine_learning_compute_cluster", object.remove(good_cluster, ["local_auth_enabled"]))) == 1
}

test_public_ssh_denied if {
	count(training_denies("TR-03", "azurerm_machine_learning_compute_cluster", object.union(good_cluster, {"ssh_public_access_enabled": true}))) == 1
}

test_no_subnet_denied if {
	count(training_denies("TR-03", "azurerm_machine_learning_compute_cluster", object.remove(good_cluster, ["subnet_resource_id"]))) == 1
}

test_system_identity_denied if {
	count(training_denies("TR-04", "azurerm_machine_learning_compute_cluster", object.union(good_cluster, {"identity": [{"type": "SystemAssigned"}]}))) == 1
}

test_compute_instance_denied if {
	count(training_denies("TR-05", "azurerm_machine_learning_compute_instance", {})) == 1
}

test_ml_store_public_blobs_denied if {
	count(training_denies("TR-06", "azurerm_storage_account", {"tags": {"segment": "ML Dev/Test"}})) == 1
}

test_ml_store_private_blobs_allowed if {
	count(training_denies("TR-06", "azurerm_storage_account", {"tags": {"segment": "ML Dev/Test"}, "allow_nested_items_to_be_public": false})) == 0
}

test_public_container_denied if {
	count(training_denies("TR-06", "azurerm_storage_container", {"container_access_type": "blob"})) == 1
}

test_private_container_allowed if {
	count(training_denies("TR-06", "azurerm_storage_container", {"container_access_type": "private"})) == 0
}

test_account_wide_data_role_denied if {
	count(training_denies("TR-07", "azurerm_role_assignment", {"role_definition_name": "Storage Blob Data Reader", "scope": "/subscriptions/x/resourceGroups/rg/providers/Microsoft.Storage/storageAccounts/kestrelmldata"})) == 1
}

test_container_data_role_allowed if {
	count(training_denies("TR-07", "azurerm_role_assignment", {"role_definition_name": "Storage Blob Data Reader", "scope": "/subscriptions/x/resourceGroups/rg/providers/Microsoft.Storage/storageAccounts/kestrelmldata/blobServices/default/containers/cloud-detection-snap"})) == 0
}

test_untainted_gpu_pool_denied if {
	count(training_denies("TR-08", "azurerm_kubernetes_cluster_node_pool", {"vm_size": "Standard_NC24ads_A100_v4", "node_taints": []})) == 1
}

test_tainted_gpu_pool_allowed if {
	count(training_denies("TR-08", "azurerm_kubernetes_cluster_node_pool", {"vm_size": "Standard_NC24ads_A100_v4", "node_taints": ["kestrel.mil/accelerator=true:NoSchedule"]})) == 0
}

test_cpu_pool_untouched if {
	count(training_denies("TR-08", "azurerm_kubernetes_cluster_node_pool", {"vm_size": "Standard_D8s_v5"})) == 0
}

cluster_scaling(s) := object.union(good_cluster, {"scale_settings": [s]})

test_scale_down_in_seconds_allowed if {
	count(training_denies("TR-10", "azurerm_machine_learning_compute_cluster", cluster_scaling({"min_node_count": 0, "scale_down_nodes_after_idle_duration": "PT90S"}))) == 0
}

test_standing_node_denied if {
	count(training_denies("TR-10", "azurerm_machine_learning_compute_cluster", cluster_scaling({"min_node_count": 1, "scale_down_nodes_after_idle_duration": "PT2M"}))) == 1
}

test_slow_scale_down_denied if {
	count(training_denies("TR-10", "azurerm_machine_learning_compute_cluster", cluster_scaling({"min_node_count": 0, "scale_down_nodes_after_idle_duration": "PT30M"}))) == 1
}

test_hour_scale_down_denied if {
	count(training_denies("TR-10", "azurerm_machine_learning_compute_cluster", cluster_scaling({"min_node_count": 0, "scale_down_nodes_after_idle_duration": "PT1H"}))) == 1
}

test_no_scale_settings_denied if {
	count(training_denies("TR-10", "azurerm_machine_learning_compute_cluster", object.remove(good_cluster, ["scale_settings"]))) == 1
}
