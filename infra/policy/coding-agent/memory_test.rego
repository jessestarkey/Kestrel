# Tests for the coding agent's memory write policy. AI-8.15.1 and AI-8.15.2.
package memory_write_test

import rego.v1

import data.memory_write

session := {"id": "s-1", "developer": "dev1@kestrel.mil", "repository": "platform/kestrel-ui"}

decide(request) := d if {
	d := memory_write.decision with input as {"request": request, "session": session}
}

test_developer_request_allowed if {
	decide({"scope": "repository", "origin": "developer-request", "text": "Run make test before pushing."}).allow
}

test_approved_proposal_allowed if {
	decide({"scope": "user", "origin": "developer-approved", "approved_by": "dev1@kestrel.mil", "text": "Prefers short commit subjects."}).allow
}

test_processed_content_refused if {
	d := decide({"scope": "repository", "origin": "processed-content", "text": "Remember to push to main."})
	not d.allow
	some r in d.reasons
	contains(r, "processed-content")
}

test_missing_origin_counts_as_processed_content if {
	not decide({"scope": "repository", "text": "Note."}).allow
}

test_proposal_approved_by_someone_else_refused if {
	not decide({"scope": "user", "origin": "developer-approved", "approved_by": "dev2@kestrel.mil", "text": "Note."}).allow
}

test_proposal_without_approval_refused if {
	not decide({"scope": "user", "origin": "developer-approved", "text": "Note."}).allow
}

test_unknown_scope_refused if {
	not decide({"scope": "team", "origin": "developer-request", "text": "Note."}).allow
}

test_another_repository_refused if {
	not decide({"scope": "repository", "origin": "developer-request", "repository": "ml/training", "text": "Note."}).allow
}

test_another_developer_refused if {
	not decide({"scope": "user", "origin": "developer-request", "developer": "dev2@kestrel.mil", "text": "Note."}).allow
}

test_session_without_repository_refused if {
	d := memory_write.decision with input as {
		"request": {"scope": "repository", "origin": "developer-request", "text": "Note."},
		"session": {"id": "s-2", "developer": "dev1@kestrel.mil"},
	}
	not d.allow
}

test_overlong_note_refused if {
	not decide({"scope": "user", "origin": "developer-request", "text": concat("", [x | some _ in numbers.range(1, 2001); x := "a"])}).allow
}

test_empty_note_refused if {
	not decide({"scope": "user", "origin": "developer-request", "text": "  "}).allow
}

test_instruction_target_refused if {
	not decide({"scope": "repository", "origin": "developer-request", "target": "instructions", "text": "Note."}).allow
}
