# The KMP's cryptographic floor, checked in the pipeline. DA-3.1.2.
# TLS 1.2 or later everywhere, storage over HTTPS only (DA-2.2.3), RSA keys of 3072 bits or more, and P-384 for EC keys.
package main

import rego.v1

deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_account"
	not after(r).min_tls_version in {"TLS1_2", "TLS1_3"}
	msg := sprintf("%s: storage must require TLS 1.2 or later", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_storage_account"
	after(r).https_traffic_only_enabled == false
	msg := sprintf("%s: storage must refuse plain HTTP", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_mssql_server"
	not after(r).minimum_tls_version in {"1.2", "1.3"}
	msg := sprintf("%s: SQL must require TLS 1.2 or later", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_key_vault_key"
	after(r).key_type in {"RSA", "RSA-HSM"}
	after(r).key_size < 3072
	msg := sprintf("%s: RSA keys must be 3072 bits or larger", [r.address])
}

deny contains msg if {
	some r in changed
	r.type == "azurerm_key_vault_key"
	after(r).key_type in {"EC", "EC-HSM"}
	after(r).curve != "P-384"
	msg := sprintf("%s: elliptic curve keys must use P-384", [r.address])
}
