# The certificate trust store, the certificate sign-in method, and the vendor access
# package. ID-1.2.1, ID-1.2.2, ID-1.2.4, ID-1.2.5, and ID-1.2.6, from
# infra/identity/external-trust.yaml.
#
# Entra ID accepts a certificate only from an authority in its PKI trust store. Each
# authority is scoped to the sign-in group allowed to use it, so an ECA certificate signs
# in only a vendor and the break-glass CA only the break-glass accounts. Every authority
# but the offline break-glass CA must publish a CRL that Entra ID can check.

locals {
  trust   = yamldecode(file("${path.module}/../external-trust.yaml"))
  anchors = { for k, a in local.trust.anchors : k => a if a.phase == 1 }
  scope_groups = {
    vendor_users = var.sign_in_groups["vendor_users"]
    break_glass  = azuread_group.break_glass.object_id
  }
  vendors = local.trust.external_users.vendors
}

variable "trust_anchor_certificates" {
  description = "Each Phase 1 trust anchor's certificate, base64-encoded DER, which the pipeline takes from its source and checks against external-trust.yaml's SHA-256. ID-1.2.1."
  type        = map(string)

  validation {
    condition     = alltrue([for k, a in yamldecode(file("${path.module}/../external-trust.yaml")).anchors : contains(keys(var.trust_anchor_certificates), k) if a.phase == 1])
    error_message = "Every Phase 1 trust anchor in external-trust.yaml needs its certificate."
  }
}

resource "msgraph_resource" "trust_store" {
  url = "directory/publicKeyInfrastructure/certificateBasedAuthConfigurations"
  body = {
    displayName = local.trust.trust_store
  }
}

resource "msgraph_resource" "trust_anchor" {
  for_each = local.anchors
  url      = "directory/publicKeyInfrastructure/certificateBasedAuthConfigurations/${msgraph_resource.trust_store.id}/certificateAuthorities"
  body = {
    displayName                  = each.value.subject
    certificateAuthorityType     = each.value.role
    certificate                  = var.trust_anchor_certificates[each.key]
    issuerSubjectKeyIdentifier   = each.value.ski
    certificateRevocationListUrl = each.value.crl
    isIssuerHintEnabled          = true
  }
}

# The certificate sign-in method: multifactor by default, CRL checking required, each
# scoped authority limited to its group, and the bindings in the register's order.
resource "msgraph_update_resource" "x509_method" {
  url = "policies/authenticationMethodsPolicy/authenticationMethodConfigurations/X509Certificate"
  body = {
    "@odata.type" = "#microsoft.graph.x509CertificateAuthenticationMethodConfiguration"
    state         = "enabled"
    includeTargets = [{
      targetType = "group"
      id         = "all_users"
    }]
    authenticationModeConfiguration = {
      x509CertificateAuthenticationDefaultMode = "x509CertificateMultiFactor"
      rules                                    = []
    }
    crlValidationConfiguration = {
      state = local.trust.revocation.require_crl ? "enabled" : "disabled"
      exemptedCertificateAuthoritiesSubjectKeyIdentifiers = [
        for k in local.trust.revocation.exempt : local.trust.anchors[k].ski
      ]
    }
    certificateAuthorityScopes = [
      for k, a in local.anchors : {
        subjectKeyIdentifier              = a.ski
        publicKeyInfrastructureIdentifier = msgraph_resource.trust_store.id
        includeTargets = [{
          targetType = "group"
          id         = local.scope_groups[a.scope]
        }]
      } if a.scope != "all"
    ]
    certificateUserBindings = [
      for b in local.trust.bindings : {
        priority             = b.priority
        x509CertificateField = b.field
        userProperty         = b.property
      }
    ]
  }
}

# Vendor engineers get access only through this package. No one requests it: IT Operations
# assigns it on the sponsor's approved request, the assignment ends with the support case,
# and the sponsor, as the account's manager, re-attests it every month.
resource "azuread_access_package_catalog" "external" {
  display_name       = "KESTREL External Users"
  description        = "Access for sponsored external users, under AMP Section 3"
  externally_visible = false
}

resource "azuread_access_package_resource_catalog_association" "vendor_pool" {
  catalog_id             = azuread_access_package_catalog.external.id
  resource_origin_id     = azuread_group.vdi["vendor"].object_id
  resource_origin_system = "AadGroup"
}

resource "azuread_access_package" "vendor_support" {
  catalog_id   = azuread_access_package_catalog.external.id
  display_name = local.vendors.package
  description  = "Sign-in to the vendor VDI host pool for one sponsored support case"
}

resource "azuread_access_package_resource_package_association" "vendor_pool" {
  access_package_id               = azuread_access_package.vendor_support.id
  catalog_resource_association_id = azuread_access_package_resource_catalog_association.vendor_pool.id
}

resource "azuread_access_package_assignment_policy" "vendor_support" {
  access_package_id = azuread_access_package.vendor_support.id
  display_name      = "Sponsored vendor engineers"
  description       = "Assigned by IT Operations on the sponsor's approved request, for one support case"
  duration_in_days  = local.vendors.max_days

  requestor_settings {
    scope_type        = "NoSubjects"
    requests_accepted = false
  }

  assignment_review_settings {
    enabled                         = true
    review_frequency                = local.vendors.review.frequency
    duration_in_days                = 7
    review_type                     = "Manager"
    access_review_timeout_behavior  = local.vendors.review.on_no_decision
    approver_justification_required = true
  }
}
