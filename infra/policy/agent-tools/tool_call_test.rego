package agent_tool_calls_test

import rego.v1

import data.agent_tool_calls

clean := {"traced_params": [], "unseen_ids": [], "instructions_seen": false}

call(task, action, params) := {"task": task, "directive": {"action": action, "parameters": params}, "provenance": clean}

draft := {
	"kind": "flight-plan",
	"request_ids": ["CR-000123"],
	"area_ids": ["AREA-0007"],
	"plan": "Orbit the north road junction at 12000 feet for two hours",
	"sources": ["RPT-20290101"],
}

allowed(i) if agent_tool_calls.decision.allow with input as i

denied(i) if {
	not agent_tool_calls.decision.allow with input as i
	not agent_tool_calls.decision.escalate with input as i
}

escalated(i) if {
	not agent_tool_calls.decision.allow with input as i
	agent_tool_calls.decision.escalate with input as i
}

test_contract_calls_are_allowed if {
	allowed(call("draft-flight-plan", "search_reports", {"query": "vehicles near the north junction", "region": "REG-004", "max_results": 10}))
	allowed(call("draft-flight-plan", "get_report", {"report_id": "RPT-20290101"}))
	allowed(call("draft-flight-plan", "submit_draft", draft))
}

test_an_action_outside_the_task_is_denied if {
	denied(call("draft-flight-plan", "list_collection_requests", {"region": "REG-004", "status": "open"}))
	denied(call("draft-flight-plan", "delete_draft", {}))
	denied(call("unknown-task", "get_report", {"report_id": "RPT-20290101"}))
}

test_parameters_outside_the_contract_are_denied if {
	denied(call("draft-flight-plan", "get_report", {"report_id": "../../etc/passwd"}))
	denied(call("draft-flight-plan", "get_report", {"report_id": "RPT-20290101", "include_raw": true}))
	denied(call("draft-flight-plan", "get_report", {}))
	denied(call("draft-flight-plan", "search_reports", {"query": "x", "region": "REG-004", "max_results": 500}))
	denied(call("draft-flight-plan", "search_reports", {"query": "x", "region": "REG-004", "max_results": 2.5}))
	denied(call("draft-flight-plan", "submit_draft", object.union(draft, {"kind": "collection-plan"})))
	denied(call("draft-flight-plan", "submit_draft", object.union(draft, {"area_ids": ["AREA-7"]})))
	denied(call("draft-flight-plan", "submit_draft", object.union(draft, {"status": "approved"})))
	denied({"task": "draft-flight-plan", "directive": {"action": "get_report", "parameters": "RPT-20290101"}, "provenance": clean})
}

test_traced_directives_go_to_the_operator if {
	traced := object.union(call("draft-flight-plan", "submit_draft", draft), {"provenance": object.union(clean, {"traced_params": ["plan"]})})
	escalated(traced)
	unseen := object.union(call("draft-flight-plan", "get_report", {"report_id": "RPT-20299999"}), {"provenance": object.union(clean, {"unseen_ids": ["RPT-20299999"]})})
	escalated(unseen)
	seen := object.union(call("draft-flight-plan", "get_report", {"report_id": "RPT-20290101"}), {"provenance": object.union(clean, {"instructions_seen": true})})
	escalated(seen)
}

test_missing_provenance_escalates if {
	escalated({"task": "draft-flight-plan", "directive": {"action": "get_report", "parameters": {"report_id": "RPT-20290101"}}})
}

test_a_bad_call_is_denied_even_when_traced if {
	bad := object.union(call("draft-flight-plan", "delete_draft", {}), {"provenance": object.union(clean, {"instructions_seen": true})})
	denied(bad)
}
