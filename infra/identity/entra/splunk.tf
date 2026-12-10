# The identity the data center's Splunk heavy forwarder uses to pull KESTREL's cloud logs.
# DE-2.2.8 and DE-2.3.5.
#
# The heavy forwarder runs on premises, so it has no managed identity or federated issuer
# to prove itself with. It signs in as this application with a certificate the program PKI
# issues, whose private key stays in CyberArk and is written to the forwarder at
# deployment. Only the public certificate comes here, from a GitLab file variable, so the
# root builds the registration without the credential until one is supplied. The logging
# root grants the service principal read access to the export hub and the workspace only.
resource "azuread_application_registration" "splunk_inputs" {
  display_name     = "KESTREL Splunk cloud log inputs"
  description      = "Pulls the security workspace's export from Event Hubs and queries its AzureDiagnostics table."
  sign_in_audience = "AzureADMyOrg"
}

resource "azuread_application_certificate" "splunk_inputs" {
  count          = var.splunk_inputs_certificate == null ? 0 : 1
  application_id = azuread_application_registration.splunk_inputs.id
  type           = "AsymmetricX509Cert"
  value          = var.splunk_inputs_certificate
}

resource "azuread_service_principal" "splunk_inputs" {
  client_id = azuread_application_registration.splunk_inputs.client_id
}

output "splunk_inputs_principal_id" {
  description = "The object ID the logging root grants read access to."
  value       = azuread_service_principal.splunk_inputs.object_id
}
