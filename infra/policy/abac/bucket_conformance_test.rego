# The bucket conformance cases. DA-1.2.3.
#
# The first case holds today's bucket policies to the data access policy. The others
# widen a grant or a principal and confirm the test reports it.
package kestrel.bucket_conformance_test

import rego.v1

import data.kestrel.bucket_conformance

zone(bucket) := data.estate.zones[bucket]

with_grant(bucket, g) := object.union(data.estate.zones, {bucket: object.union(zone(bucket), {"grants": array.concat(zone(bucket).grants, [g])})})

test_every_bucket_grant_is_one_the_policy_makes if {
	count(bucket_conformance.violations) == 0
}

test_a_team_granted_the_other_vendor_zone_is_reported if {
	zones := with_grant("kestrel-mt1-data-lake", {"principal": "mt2-workloads", "access": "write", "prefix": ""})
	count(bucket_conformance.violations) > 0 with data.estate.zones as zones
}

test_a_team_writing_the_whole_report_bucket_is_reported if {
	zones := with_grant("kestrel-shared-reports", {"principal": "mt1-workloads", "access": "write", "prefix": ""})
	count(bucket_conformance.violations) > 0 with data.estate.zones as zones
}

test_the_ml_team_writing_a_mission_zone_is_reported if {
	zones := with_grant("kestrel-mt1-data-lake", {"principal": "ml-training", "access": "write", "prefix": ""})
	count(bucket_conformance.violations) > 0 with data.estate.zones as zones
}

test_a_grant_to_an_unknown_group_is_reported if {
	zones := with_grant("kestrel-mt1-data-lake", {"principal": "contractors", "access": "read", "prefix": ""})
	count(bucket_conformance.violations) > 0 with data.estate.zones as zones
}

test_a_grant_under_an_empty_prefix_is_reported if {
	zones := with_grant("kestrel-mt1-data-lake", {"principal": "data-team", "access": "read", "prefix": "scratch/"})
	count(bucket_conformance.violations) > 0 with data.estate.zones as zones
}

test_a_suspended_principal_is_reported if {
	p := object.union(data.estate.principals, {"catalog-scan": object.union(data.estate.principals["catalog-scan"], {"subject": object.union(data.estate.principals["catalog-scan"].subject, {"eligibility": "suspended"})})})
	count(bucket_conformance.violations) > 0 with data.estate.principals as p
}
