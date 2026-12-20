# The fixed access cases. DA-1.2.4, under DMP Section 1.
#
# Every change to the policy, the attribute schema, or the classification labels runs
# these before it deploys. The deny cases come first, one or more for every dissemination
# control, the vendor split, provenance, and each way a request can be malformed, because
# a suite of allow cases alone still passes when the policy grants everyone everything.
# check_attributes.py fails the suite if any control or vendor value lacks a deny case.
package kestrel.data_access_test

import rego.v1

import data.kestrel.data_access

# A Mission Team 1 analyst the PSO records as eligible, a United States citizen with
# Payload Vendor A rights.
analyst := {"eligibility": "eligible", "team": "Mission Team 1", "role": "analyst", "affiliation": "government", "citizenship": "USA", "vendor_rights": ["Payload Vendor A"]}

# A Mission Team 1 record under Vendor A's terms, NOFORN, with verified provenance.
labels := {
	"kestrel-info-type": "2",
	"kestrel-cui-category": "General Intelligence",
	"kestrel-dissemination": "NOFORN",
	"kestrel-owner": "Mission Team 1",
	"kestrel-vendor": "Payload Vendor A",
	"kestrel-provenance": "verified",
}

req(subject, record, action) := {"subject": subject, "resource": {"labels": record}, "action": action}

denied(r) if not data_access.allow with input as r

# Deny cases.

test_deny_noforn_to_a_foreign_national if {
	denied(req(object.union(analyst, {"citizenship": "GBR"}), labels, "read"))
}

test_deny_a_subject_with_no_citizenship if {
	denied(req(object.remove(analyst, ["citizenship"]), labels, "read"))
}

test_deny_fedcon_to_a_vendor_engineer if {
	r := object.union(labels, {"kestrel-dissemination": "FEDCON", "kestrel-vendor": "none"})
	denied(req(object.union(analyst, {"affiliation": "vendor"}), r, "read"))
}

test_deny_fedcon_to_a_partner if {
	r := object.union(labels, {"kestrel-dissemination": "FEDCON", "kestrel-vendor": "none"})
	denied(req(object.union(analyst, {"affiliation": "partner", "citizenship": "AUS", "partner_nation": "AUS"}), r, "read"))
}

test_deny_rel_to_a_nation_it_does_not_name if {
	r := object.union(labels, {"kestrel-dissemination": "REL TO USA, GBR", "kestrel-info-type": "4", "kestrel-vendor": "none"})
	denied(req({"eligibility": "eligible", "team": "Mission Team 1", "role": "analyst", "affiliation": "partner", "citizenship": "AUS", "partner_nation": "AUS"}, r, "read"))
}

test_deny_vendor_a_data_without_vendor_a_rights if {
	denied(req(object.union(analyst, {"vendor_rights": ["Payload Vendor B"]}), labels, "read"))
}

test_deny_vendor_b_data_without_vendor_b_rights if {
	r := object.union(labels, {"kestrel-vendor": "Payload Vendor B", "kestrel-owner": "Mission Team 2"})
	denied(req(object.union(analyst, {"team": "Mission Team 2"}), r, "read"))
}

test_deny_vendor_data_to_the_data_team_without_rights if {
	denied(req(object.union(analyst, {"team": "Data Team", "vendor_rights": []}), labels, "read"))
}

test_deny_training_on_unverified_provenance if {
	r := object.union(labels, {"kestrel-info-type": "7", "kestrel-owner": "ML Team", "kestrel-provenance": "unverified"})
	denied(req(object.union(analyst, {"team": "ML Team"}), r, "train"))
}

test_deny_training_on_a_record_with_no_provenance_label if {
	r := object.remove(object.union(labels, {"kestrel-info-type": "7", "kestrel-owner": "ML Team"}), ["kestrel-provenance"])
	denied(req(object.union(analyst, {"team": "ML Team"}), r, "train"))
}

test_deny_export_of_unverified_provenance if {
	denied(req(analyst, object.union(labels, {"kestrel-provenance": "unverified"}), "export"))
}

test_deny_release_of_information_not_marked_rel_to if {
	denied(req(analyst, labels, "release"))
}

test_deny_training_outside_the_training_zone if {
	denied(req(object.union(analyst, {"team": "ML Team"}), labels, "train"))
}

test_deny_another_team_reading_raw_products if {
	r := object.union(labels, {"kestrel-owner": "Mission Team 2"})
	denied(req(analyst, r, "read"))
}

test_deny_a_record_missing_a_required_label if {
	denied(req(analyst, object.remove(labels, ["kestrel-dissemination"]), "read"))
}

test_deny_an_unknown_dissemination_control if {
	denied(req(analyst, object.union(labels, {"kestrel-dissemination": "ORCON"}), "read"))
}

test_deny_an_unknown_owner if {
	denied(req(object.union(analyst, {"team": "Mission Team 3"}), object.union(labels, {"kestrel-owner": "Mission Team 3"}), "read"))
}

test_deny_an_unknown_action if {
	denied(req(analyst, labels, "delete"))
}

test_deny_a_subject_with_no_role if {
	denied(req(object.remove(analyst, ["role"]), labels, "read"))
}

test_deny_an_empty_request if {
	denied({})
}

test_deny_a_subject_the_pso_suspended if {
	denied(req(object.union(analyst, {"eligibility": "suspended"}), labels, "read"))
}

test_deny_a_subject_the_pso_withdrew if {
	denied(req(object.union(analyst, {"eligibility": "withdrawn"}), labels, "read"))
}

test_deny_a_subject_with_no_eligibility_record if {
	denied(req(object.remove(analyst, ["eligibility"]), labels, "read"))
}

test_deny_a_backup_by_a_team_other_than_the_platform_team if {
	denied(req(analyst, labels, "backup"))
}

test_deny_a_backup_of_vendor_data_without_its_rights if {
	denied(req(object.union(analyst, {"team": "Platform Team", "role": "administrator", "vendor_rights": []}), labels, "backup"))
}

# Allow cases, each the narrowest grant that should hold.

test_allow_the_owning_team_reads_its_vendor_data if {
	data_access.allow with input as req(analyst, labels, "read")
}

test_allow_any_team_reads_a_finished_report if {
	r := object.union(labels, {"kestrel-info-type": "3", "kestrel-owner": "Mission Team 2", "kestrel-vendor": "none"})
	data_access.allow with input as req(analyst, r, "read")
}

test_allow_a_named_partner_reads_released_intelligence if {
	r := object.union(labels, {"kestrel-dissemination": "REL TO USA, GBR", "kestrel-info-type": "4", "kestrel-vendor": "none"})
	data_access.allow with input as req({"eligibility": "eligible", "team": "Mission Team 1", "role": "analyst", "affiliation": "partner", "citizenship": "GBR", "partner_nation": "GBR"}, r, "read")
}

test_allow_the_owner_releases_rel_to_information if {
	r := object.union(labels, {"kestrel-dissemination": "REL TO USA, GBR", "kestrel-info-type": "4"})
	data_access.allow with input as req(analyst, r, "release")
}

test_allow_the_ml_team_trains_on_verified_released_data if {
	r := object.union(labels, {"kestrel-info-type": "7", "kestrel-owner": "ML Team", "kestrel-vendor": "none"})
	data_access.allow with input as req(object.union(analyst, {"team": "ML Team"}), r, "train")
}

test_allow_a_performer_reads_fedcon_information if {
	r := object.union(labels, {"kestrel-dissemination": "FEDCON", "kestrel-info-type": "9", "kestrel-owner": "Platform Team", "kestrel-vendor": "none"})
	data_access.allow with input as req({"eligibility": "eligible", "team": "Platform Team", "role": "engineer", "affiliation": "performer", "citizenship": "USA"}, r, "read")
}

test_the_decision_names_every_reason if {
	d := data_access.decision with input as req(object.union(analyst, {"citizenship": "GBR", "vendor_rights": []}), labels, "read")
	not d.allow
	count(d.reasons) == 2
}

test_allow_the_backup_service_copies_vendor_data if {
	backup := object.union(analyst, {"team": "Platform Team", "role": "administrator", "vendor_rights": ["Payload Vendor A", "Payload Vendor B"]})
	data_access.allow with input as req(backup, labels, "backup")
}

test_an_unverified_read_carries_the_flag_obligation if {
	d := data_access.decision with input as req(analyst, object.union(labels, {"kestrel-provenance": "unverified"}), "read")
	d.allow
	d.obligations == {"flag-unverified-provenance"}
}

test_a_verified_read_carries_no_obligation if {
	d := data_access.decision with input as req(analyst, labels, "read")
	count(d.obligations) == 0
}
