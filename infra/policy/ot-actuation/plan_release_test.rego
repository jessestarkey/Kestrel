package plan_release_test

import rego.v1

import data.plan_release

good := {
	"plan": {"id": "FP-0001", "sha256": "9f2c", "drafted_by": "mission-planning-agent"},
	"approval": {
		"plan_id": "FP-0001",
		"plan_sha256": "9f2c",
		"approver": "operator-07",
		"approver_groups": ["KESTREL-FLT-UAS-Operators"],
		"auth_method": "piv",
		"approved_at": "2099-01-01T10:00:00Z",
		"nonce": "n-1",
	},
	"release": {"requested_by": "operator-approval-queue"},
	"now": "2099-01-01T10:05:00Z",
	"spent_nonces": ["n-0"],
}

refused(patch) if {
	bad := json.patch(good, patch)
	not plan_release.allow with input as bad
	count(plan_release.deny) > 0 with input as bad
}

test_an_operator_approval_releases_the_plan if {
	plan_release.allow with input as good
}

test_the_audit_record_names_the_approver_and_time if {
	a := plan_release.audit with input as good
	a.approver == "operator-07"
	a.approved_at == "2099-01-01T10:00:00Z"
	a.allowed == true
}

test_a_refusal_is_still_audited if {
	bad := json.patch(good, [{"op": "remove", "path": "/approval"}])
	a := plan_release.audit with input as bad
	a.allowed == false
	count(a.reasons) > 0
}

test_no_approval_is_refused if {
	refused([{"op": "remove", "path": "/approval"}])
}

test_the_agent_approving_itself_is_refused if {
	refused([{"op": "replace", "path": "/approval/approver", "value": "mission-planning-agent"}])
}

test_the_drafter_approving_is_refused if {
	refused([{"op": "replace", "path": "/plan/drafted_by", "value": "operator-07"}])
}

test_a_non_operator_is_refused if {
	refused([{"op": "replace", "path": "/approval/approver_groups", "value": ["KESTREL-MT2-Signals-Analysts"]}])
}

test_an_approval_without_a_smart_card_is_refused if {
	refused([{"op": "replace", "path": "/approval/auth_method", "value": "password"}])
}

test_a_plan_changed_after_approval_is_refused if {
	refused([{"op": "replace", "path": "/plan/sha256", "value": "77aa"}])
}

test_an_approval_for_another_plan_is_refused if {
	refused([{"op": "replace", "path": "/approval/plan_id", "value": "FP-0002"}])
}

test_an_expired_approval_is_refused if {
	refused([{"op": "replace", "path": "/now", "value": "2099-01-01T10:16:00Z"}])
}

test_an_approval_from_the_future_is_refused if {
	refused([{"op": "replace", "path": "/approval/approved_at", "value": "2099-01-01T10:06:00Z"}])
}

test_a_replayed_approval_is_refused if {
	refused([{"op": "replace", "path": "/spent_nonces", "value": ["n-0", "n-1"]}])
}

test_the_agent_releasing_is_refused if {
	refused([{"op": "replace", "path": "/release/requested_by", "value": "mission-planning-agent"}])
}

test_anyone_but_the_queue_releasing_is_refused if {
	refused([{"op": "replace", "path": "/release/requested_by", "value": "operator-07"}])
}
