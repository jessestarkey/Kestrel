# The flow cases. DA-1.2.6, under DMP Section 1.
#
# Deny cases come first, one for each rule no user or data owner can override, then the
# review cases for the aggregates the classification guidance names, then the flows the
# system description permits.
package kestrel.data_flow_test

import rego.v1

import data.kestrel.data_flow

# A Data Team curator, who reads every zone under both vendors' agreements.
curator := {"eligibility": "eligible", "team": "Data Team", "role": "engineer", "affiliation": "government", "citizenship": "USA", "vendor_rights": ["Payload Vendor A", "Payload Vendor B"]}

rec(from, row, owner, vendor) := {"from": from, "labels": {
	"kestrel-info-type": row,
	"kestrel-cui-category": "General Intelligence",
	"kestrel-dissemination": "NOFORN",
	"kestrel-owner": owner,
	"kestrel-vendor": vendor,
	"kestrel-provenance": "verified",
}}

mt1(row) := rec("kestrel-mt1-data-lake", row, "Mission Team 1", "Payload Vendor A")

mt2(row) := rec("kestrel-mt2-data-lake", row, "Mission Team 2", "Payload Vendor B")

flow(records, to, prefix) := {"subject": curator, "records": records, "to": to, "prefix": prefix}

result(r) := x if {
	x := data_flow.result with input as r
}

# Deny cases.

test_deny_vendor_a_data_into_the_vendor_b_zone if {
	result(flow([mt1("2")], "kestrel-mt2-data-lake", "")) == "deny"
}

test_deny_a_row_the_destination_may_not_hold if {
	result(flow([mt1("1")], "kestrel-ml-training", "raw/")) == "deny"
}

test_deny_training_data_landing_outside_raw if {
	result(flow([mt1("7")], "kestrel-ml-training", "lakefs/")) == "deny"
}

test_deny_training_data_of_unverified_provenance if {
	r := object.union(mt1("7"), {"labels": object.union(mt1("7").labels, {"kestrel-provenance": "unverified"})})
	result(flow([r], "kestrel-ml-training", "raw/")) == "deny"
}

test_deny_a_report_published_under_another_team_prefix if {
	result(flow([mt1("3")], "kestrel-shared-reports", "mission-team-2/")) == "deny"
}

test_deny_a_move_no_flow_names if {
	r := rec("kestrel-shared-reports", "3", "Mission Team 1", "none")
	result(flow([r], "kestrel-mt1-data-lake", "")) == "deny"
}

test_deny_a_mover_without_the_vendor_rights if {
	mover := object.union(curator, {"vendor_rights": ["Payload Vendor B"]})
	result({"subject": mover, "records": [mt1("7")], "to": "kestrel-ml-training", "prefix": "raw/"}) == "deny"
}

test_deny_an_unknown_destination if {
	result(flow([mt1("7")], "kestrel-partner-share", "")) == "deny"
}

test_deny_a_request_with_no_records if {
	result(flow([], "kestrel-ml-training", "raw/")) == "deny"
}

# Review cases.

test_review_a_product_fusing_both_vendors if {
	r := object.union(flow([mt1("7"), mt2("7")], "kestrel-ml-training", "raw/"), {"aggregate": true})
	result(r) == "review"
}

test_review_a_plan_joined_to_its_collection if {
	r := object.union(flow([mt1("5"), mt1("1")], "kestrel-mt1-data-lake", ""), {"aggregate": true})
	d := data_flow.decision with input as r
	d.result == "review"
	count(d.reviews) == 1
}

# Allow cases.

test_allow_f18_release_into_the_training_zone if {
	result(flow([mt1("7"), mt2("7")], "kestrel-ml-training", "raw/")) == "allow"
}

test_allow_a_team_publishing_its_report if {
	result(flow([mt1("3")], "kestrel-shared-reports", "mission-team-1/")) == "allow"
}

test_allow_a_move_inside_one_zone if {
	result(flow([mt1("2")], "kestrel-mt1-data-lake", "products/")) == "allow"
}
