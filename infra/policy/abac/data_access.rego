# KESTREL's data access policy, deciding each request from subject, resource, action, and
# environment attributes. DA-1.2.1, DA-1.2.4, and DA-1.2.5, under DMP Section 1.
#
# The input carries the subject's attributes from the identity provider, the record's
# labels as written at ingest, and the action. data.schema, rendered from
# infra/catalog/attributes.yaml, maps each label key to its resource attribute and lists
# every attribute's permitted values. A request is allowed only when no rule denies it and
# one grant admits it, so a missing label, an unknown value, or a case no grant covers is
# refused. The policy decision service (DA-1.2.2, infra/access/enforcement.yaml) runs this
# same policy as a signed bundle.
package kestrel.data_access

import rego.v1

schema := data.schema

# The record's resource attributes, read from its labels through the schema's mapping.
resource[attr] := value if {
	some key, value in input.resource.labels
	attr := schema.label_keys[key]
}

# A record ingested before the provenance ledger reads unverified (labels.yaml).
provenance := object.get(resource, "provenance", "unverified")

# The dissemination control, and the nations a REL TO names, as in "REL TO USA, GBR".
control := "REL TO" if startswith(resource.dissemination, "REL TO ")

control := resource.dissemination if not startswith(resource.dissemination, "REL TO ")

rel_to_nations := {trim_space(n) | some n in split(trim_prefix(resource.dissemination, "REL TO "), ",")} if {
	control == "REL TO"
}

subject := input.subject

# The fixed rules no grant can override.

deny contains sprintf("the record has no %v label", [key]) if {
	some key in schema.required_labels
	not input.resource.labels[key]
}

deny contains sprintf("%v is not a value the schema admits for %v", [resource[attr], attr]) if {
	some attr in ["owner", "vendor", "provenance", "info_type", "source"]
	resource[attr]
	not resource[attr] in schema.values[sprintf("resource.%v", [attr])]
}

deny contains sprintf("%v is not a dissemination control the schema admits", [control]) if {
	not control in schema.values["resource.dissemination"]
}

deny contains sprintf("%v is not an action the schema admits", [input.action]) if {
	not input.action in schema.values.action
}

deny contains sprintf("the subject's %v is missing or not a value the schema admits", [attr]) if {
	some attr in ["team", "role", "affiliation"]
	not object.get(subject, attr, "") in schema.values[sprintf("subject.%v", [attr])]
}

# DA-1.2.5. Only a person the PSO records as eligible reaches any record, whatever else
# they hold. A suspension or withdrawal takes effect on the next request.
deny contains "the PSO does not record the subject as eligible for KESTREL access" if {
	object.get(subject, "eligibility", "") != "eligible"
}

deny contains "NOFORN information goes to United States citizens only" if {
	control == "NOFORN"
	object.get(subject, "citizenship", "") != "USA"
}

deny contains "FEDCON information goes to government staff and the performer only" if {
	control == "FEDCON"
	not subject.affiliation in {"government", "performer"}
}

deny contains "REL TO information goes to United States citizens and the nations it names" if {
	control == "REL TO"
	object.get(subject, "citizenship", "") != "USA"
	not subject.partner_nation in rel_to_nations
}

# The payload vendor split, kept like a compartment: a record under a vendor's terms
# reaches only a subject holding that vendor's rights.
deny contains sprintf("the subject holds no rights to %v data", [resource.vendor]) if {
	resource.vendor != "none"
	not resource.vendor in object.get(subject, "vendor_rights", [])
}

deny contains "data of unverified provenance never trains a model, leaves KESTREL, or reaches a partner" if {
	provenance != "verified"
	input.action in {"train", "export", "release"}
}

deny contains "only information marked REL TO may be released" if {
	input.action == "release"
	control != "REL TO"
}

# The grants. Each admits a team to an action on the records that team may handle.

grant if {
	input.action in {"read", "write", "export", "release"}
	subject.team == resource.owner
}

# Finished reports and released intelligence (CCSD rows 3 and 4) are read across teams.
grant if {
	input.action == "read"
	resource.info_type in {"3", "4"}
}

# The Data Team writes labels and curates every zone.
grant if {
	input.action in {"read", "write"}
	subject.team == "Data Team"
}

# The ML Team trains only on data released for training (CCSD row 7).
grant if {
	input.action == "train"
	subject.team == "ML Team"
	resource.info_type == "7"
}

# The Platform Team's backup service copies every zone for recovery and uses no content.
# It still meets every rule above, so it holds both vendors' rights (DA-1.2.3).
grant if {
	input.action == "backup"
	subject.team == "Platform Team"
}

default allow := false

allow if {
	count(deny) == 0
	grant
}

# Obligations the enforcement point must carry out with an allow (DA-1.2.2). A read of a
# record without verified provenance is allowed, since stopping an analyst's read has an
# availability cost, but the workbench or report index must flag the record.
obligations contains "flag-unverified-provenance" if {
	allow
	input.action == "read"
	provenance != "verified"
}

decision := {"allow": allow, "reasons": deny, "obligations": obligations, "schema_version": schema.version}
