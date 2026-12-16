# Microsoft Graph application roles for the workload identities that read the directory,
# from ../workloads.yaml's graph_roles. AP-4.3.2.
#
# The release runner's identity reads users and their group memberships, so the release
# gate can resolve each approver and author of a merge to a person and check the
# approver's entitlement. No other workload reads Graph, and none may write to it, which
# check_workloads.py enforces.
locals {
  graph_grants = merge([
    for w in yamldecode(file("${path.module}/../workloads.yaml")).identities : {
      for r in try(w.graph_roles, []) : "${w.name}|${r}" => { identity = w.name, role = r }
    }
  ]...)
}

# Microsoft Graph's own service principal, by its well-known application ID.
data "azuread_service_principal" "graph" {
  client_id = "00000003-0000-0000-c000-000000000000"
}

resource "azuread_app_role_assignment" "graph" {
  for_each            = local.graph_grants
  app_role_id         = data.azuread_service_principal.graph.app_role_ids[each.value.role]
  principal_object_id = var.workload_principal_ids[each.value.identity]
  resource_object_id  = data.azuread_service_principal.graph.object_id
}
