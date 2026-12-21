# The operator approval queue's release gate. AI-1.8.4, under AISP Section 5.
#
# The queue calls this policy before it releases an approved plan toward a station over
# F34. The input carries the plan, the operator's approval, the release request, the
# current time, and the approval nonces the queue has already spent. A plan is released
# only when a UAS operator other than its drafter approved that exact plan, by smart card,
# within the validity window, and only the queue's own identity asks for the release. The
# agent can draft but holds no identity this policy accepts, so it cannot approve or
# release its own output. Every decision returns the audit record the queue logs.
package plan_release

import rego.v1

cfg := data.ot_actuation

approval := object.get(input, "approval", {})

deny contains "the release names no operator approval" if {
	not input.approval
}

deny contains msg if {
	approval.approver in cfg.agent_identities
	msg := sprintf("%v is an AI agent identity, which may never approve", [approval.approver])
}

deny contains "the approver drafted the plan" if {
	approval.approver == input.plan.drafted_by
}

deny contains msg if {
	input.approval
	not cfg.approver_group in object.get(approval, "approver_groups", [])
	msg := sprintf("%v is not a UAS operator", [object.get(approval, "approver", "missing")])
}

deny contains "the approval was not made with a smart card" if {
	input.approval
	object.get(approval, "auth_method", "") != cfg.auth_method
}

deny contains "the approval covers a different version of the plan" if {
	input.approval
	object.get(approval, "plan_sha256", "") != input.plan.sha256
}

deny contains "the approval names a different plan" if {
	input.approval
	object.get(approval, "plan_id", "") != input.plan.id
}

deny contains "the approval has expired" if {
	age_ns := time.parse_rfc3339_ns(input.now) - time.parse_rfc3339_ns(approval.approved_at)
	age_ns > cfg.approval_valid_minutes * 60000000000
}

deny contains "the approval is dated after the release" if {
	time.parse_rfc3339_ns(approval.approved_at) > time.parse_rfc3339_ns(input.now)
}

deny contains "the approval has already released a plan" if {
	approval.nonce in object.get(input, "spent_nonces", [])
}

deny contains msg if {
	input.release.requested_by != cfg.release_identity
	msg := sprintf("%v may not release a plan, only the approval queue may", [input.release.requested_by])
}

default allow := false

allow if count(deny) == 0

# The record the queue writes for every decision, released or refused.
audit := {
	"plan": input.plan.id,
	"plan_sha256": input.plan.sha256,
	"approver": object.get(approval, "approver", null),
	"approved_at": object.get(approval, "approved_at", null),
	"released_by": input.release.requested_by,
	"decided_at": input.now,
	"allowed": allow,
	"reasons": deny,
}
