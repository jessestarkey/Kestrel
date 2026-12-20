# Compartment separation and flow enforcement between data lake zones. DA-1.2.6, under DMP
# Section 1.
#
# Every job that moves records between zones, or builds one product from several records,
# asks this policy first through the decision service. The input names the subject, the
# destination zone and prefix, each record with its labels and the zone it comes from, and
# whether the records become one aggregate product. The rules are non-discretionary: no
# grant, user, or data owner can override a deny. A flow is allowed only where
# infra/access/separation.yaml names it, a record never crosses the payload vendor split,
# and a zone takes only the CCSD rows the store register lists for it. An aggregate the
# classification guidance names is held for review rather than denied.
# data.estate is rendered by infra/access/render_estate.py.
package kestrel.data_flow

import rego.v1

import data.kestrel.data_access

estate := data.estate

dest := estate.zones[input.to]

prefix := object.get(input, "prefix", "")

deny contains sprintf("%v is not a data lake zone", [input.to]) if not dest

deny contains "the request names no records" if count(object.get(input, "records", [])) == 0

# The subject must be allowed to read every record it moves.
deny contains sprintf("the subject may not read record %v", [i]) if {
	some i, rec in input.records
	not data_access.allow with input as {"subject": input.subject, "resource": {"labels": rec.labels}, "action": "read"}
}

# The vendor split, kept as a compartment.
deny contains sprintf("record %v is %v data, which %v may not hold", [i, rec.labels["kestrel-vendor"], input.to]) if {
	some i, rec in input.records
	dest.vendor != "none"
	not rec.labels["kestrel-vendor"] in {"none", dest.vendor}
}

# Each zone takes only the CCSD rows the store register lists for it.
deny contains sprintf("record %v is CCSD row %v, which %v may not hold", [i, rec.labels["kestrel-info-type"], input.to]) if {
	some i, rec in input.records
	not rec.labels["kestrel-info-type"] in dest.rows
}

# A move between two zones needs a named flow.
deny contains sprintf("no flow carries record %v from %v to %v", [i, rec.from, input.to]) if {
	some i, rec in input.records
	rec.from != input.to
	count(flows_for(rec)) == 0
}

flows_for(rec) := [f |
	some f in estate.flows
	f.to == input.to
	rec.from in f.from
	rec.labels["kestrel-info-type"] in f.rows
	object.get(rec.labels, "kestrel-provenance", "unverified") == f.provenance
	lands(f, rec)
]

lands(f, rec) if {
	f.lands_under != "own-team"
	startswith(prefix, f.lands_under)
}

lands(f, rec) if {
	f.lands_under == "own-team"
	prefix == dest.team_prefixes[rec.labels["kestrel-owner"]]
}

# The aggregates the classification guidance names. A rule matches when each of its
# conditions matches some record in the product.
label_key(k) := sprintf("kestrel-%v", [replace(k, "_", "-")])

matches(cond) if {
	some rec in input.records
	every k, v in cond {
		rec.labels[label_key(k)] == v
	}
}

review contains sprintf("%v: %v review it, since %v", [rule.id, rule.reviewer, lower(rule.why)]) if {
	object.get(input, "aggregate", false)
	some rule in estate.aggregation
	every cond in rule.when {
		matches(cond)
	}
}

default result := "deny"

result := "allow" if {
	count(deny) == 0
	count(review) == 0
}

result := "review" if {
	count(deny) == 0
	count(review) > 0
}

decision := {"result": result, "reasons": deny, "reviews": review}
