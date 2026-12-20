# Each data lake zone's bucket policy, held to the data access policy. DA-1.2.3, under DMP
# Section 1.
#
# StorageGRID enforces a bucket policy for every group that holds its own S3 credentials,
# so those groups never ask the decision service. This test asks the data access policy
# about every grant instead: for each grant, each representative record under the grant's
# prefix, and the principal's subject attributes, the policy must allow the action the
# grant's access level stands for. A bucket grant the policy would refuse is a violation,
# so the bucket policies cannot grant what the attribute policy denies.
# data.estate is rendered by infra/access/render_estate.py.
package kestrel.bucket_conformance

import rego.v1

import data.kestrel.data_access

estate := data.estate

covers(g, rec) if g.prefix == ""

covers(g, rec) if {
	g.prefix != ""
	startswith(rec.prefix, g.prefix)
}

violations contains sprintf("%v: %v may %v %v, which the data access policy refuses (%v)", [bucket, g.principal, action, rec.labels, reasons]) if {
	some bucket, zone in estate.zones
	some g in zone.grants
	p := estate.principals[g.principal]
	action := p.actions[g.access]
	some rec in zone.records
	covers(g, rec)
	r := {"subject": p.subject, "resource": {"labels": rec.labels}, "action": action}
	not data_access.allow with input as r
	reasons := data_access.deny with input as r
}

violations contains sprintf("%v: grants %v, which has no subject attributes in enforcement.yaml", [bucket, g.principal]) if {
	some bucket, zone in estate.zones
	some g in zone.grants
	not estate.principals[g.principal]
}

violations contains sprintf("%v: grants %v %v access, which stands for no policy action", [bucket, g.principal, g.access]) if {
	some bucket, zone in estate.zones
	some g in zone.grants
	p := estate.principals[g.principal]
	not p.actions[g.access]
}

violations contains sprintf("%v: grants %v under %v, where no representative record sits", [bucket, g.principal, g.prefix]) if {
	some bucket, zone in estate.zones
	some g in zone.grants
	count([rec | some rec in zone.records; covers(g, rec)]) == 0
}
