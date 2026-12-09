# Encryption at rest, checked in the pipeline before Azure Policy sees a change. DA-2.4.1.
# Every virtual machine and node pool encrypts at the host, every VM and cluster disk is
# encrypted through a disk encryption set, and storage, SQL, and PostgreSQL take customer-managed keys
# set on the resource itself (KMP, Section 2).
package main

import rego.v1

vm_types := {"azurerm_linux_virtual_machine", "azurerm_windows_virtual_machine"}

# A resource ID or key ID that is actually set, not missing, null, or empty.
has_id(x) if {
	is_string(x)
	x != ""
}

# A planned value, or null where the plan leaves it out, so a missing value fails has_id.
value(a, k) := v if {
	v := a[k]
} else := null

os_disk_set(a) := v if {
	v := a.os_disk[0].disk_encryption_set_id
} else := null

deny contains msg if {
	some r in changed
	r.type in vm_types
	not after(r).encryption_at_host_enabled == true
	msg := sprintf("%s: virtual machines must encrypt at the host", [r.address])
}

deny contains msg if {
	some r in changed
	r.type in vm_types
	not has_id(os_disk_set(after(r)))
	msg := sprintf("%s: the OS disk must use a disk encryption set with a customer-managed key", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_kubernetes_cluster"
	not after(r).default_node_pool[0].host_encryption_enabled == true
	msg := sprintf("%s: the system pool must encrypt at the host", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_kubernetes_cluster"
	not has_id(value(after(r), "disk_encryption_set_id"))
	msg := sprintf("%s: node disks must use a disk encryption set with a customer-managed key", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_kubernetes_cluster_node_pool"
	not after(r).host_encryption_enabled == true
	msg := sprintf("%s: node pools must encrypt at the host", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_account"
	not after(r).infrastructure_encryption_enabled == true
	msg := sprintf("%s: storage must turn on infrastructure encryption", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_account"
	count(object.get(after(r), "customer_managed_key", [])) == 0
	msg := sprintf("%s: storage must use a customer-managed key", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_mssql_server"
	not has_id(value(after(r), "transparent_data_encryption_key_vault_key_id"))
	msg := sprintf("%s: SQL must protect its data with a customer-managed key", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_postgresql_flexible_server"
	count(object.get(after(r), "customer_managed_key", [])) == 0
	msg := sprintf("%s: PostgreSQL must protect its data with a customer-managed key", [r.address])
}
