# Custom non-privileged roles on the edge applications that define their own
# authorization. ID-2.4.3, from ../non-privileged.yaml under AMP Section 5.
#
# Each application with an Entra app role gets its registration here, with one role per
# custom role and nothing else, so no default access role exists. Its service principal
# requires an assignment, and only the bundle groups whose grants hold the role receive
# it. The application reads the roles claim and refuses a token that carries none of its
# roles. The partner API's role is enforced in API Management instead, which maps each
# partner system's certificate to its nation, since partner systems carry no Entra token.

locals {
  np           = yamldecode(file("${path.module}/../non-privileged.yaml"))
  custom_entra = { for c in local.np.custom_roles : c.id => c if c.enforced_by == "entra-app-role" }
  custom_apps  = toset([for c in local.custom_entra : c.application])
  custom_grants = { for x in flatten([
    for g in local.np.grants : [
      for r in g.roles : [
        for i, grp in try(var.sso_bundle_groups[g.bundle], []) : {
          key = "${r.role}|${g.bundle}|${i}", role = r.role, group = grp
        }
      ] if r.platform == "custom" && contains(keys(local.custom_entra), r.role)
    ]
  ]) : x.key => x }
}

resource "azuread_application" "custom" {
  for_each                       = local.custom_apps
  display_name                   = "KESTREL ${each.key}"
  sign_in_audience               = "AzureADMyOrg"
  fallback_public_client_enabled = false
  prevent_duplicate_names        = true

  api {
    requested_access_token_version = 2
  }

  dynamic "app_role" {
    for_each = { for k, c in local.custom_entra : k => c if c.application == each.key }
    content {
      id                   = app_role.value.app_role_id
      value                = app_role.value.value
      display_name         = "${app_role.value.team} analyst"
      description          = join(", ", app_role.value.permissions)
      allowed_member_types = ["User"]
      enabled              = true
    }
  }
}

resource "azuread_service_principal" "custom" {
  for_each                     = local.custom_apps
  client_id                    = azuread_application.custom[each.key].client_id
  app_role_assignment_required = true
}

resource "azuread_app_role_assignment" "custom" {
  for_each            = local.custom_grants
  app_role_id         = local.custom_entra[each.value.role].app_role_id
  principal_object_id = each.value.group
  resource_object_id  = azuread_service_principal.custom[local.custom_entra[each.value.role].application].object_id
}
