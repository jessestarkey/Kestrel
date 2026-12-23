# The planning tool gateway's decision on each tool call. AI-8.7.1 and AI-8.7.2, under
# AISP Section 2 and infra/agent-tools/contracts.yaml.
#
# The gateway asks this policy about every directive before dispatch. The input carries
# the operator's task, the directive's action and parameters, and the provenance the
# gateway traced: which text parameters repeat untrusted content, which identifiers it
# has not seen in a validated response or the operator's request, and whether embedded
# instructions appeared in the session. A directive is allowed only when its action is
# one the task authorizes and every parameter matches the action's contract. A traced
# directive is escalated to the operator rather than allowed. Anything this policy does
# not decide, the gateway refuses.
package agent_tool_calls

import rego.v1

cfg := data.agent_tools

directive := object.get(input, "directive", {})

action := object.get(directive, "action", "")

params := object.get(directive, "parameters", {})

task := object.get(cfg.tasks, object.get(input, "task", ""), null)

contract := object.get(cfg.actions, action, null)

deny contains msg if {
	task == null
	msg := sprintf("%v is not a task the agent may run", [object.get(input, "task", "")])
}

deny contains msg if {
	task != null
	not action in task.actions
	msg := sprintf("%v is not an action the task authorizes", [action])
}

deny contains msg if {
	contract == null
	msg := sprintf("%v has no action contract", [action])
}

deny contains "the parameters are not an object" if {
	not is_object(params)
}

deny contains msg if {
	contract != null
	some name, _ in params
	not contract.params[name]
	msg := sprintf("%v is not a parameter of %v", [name, action])
}

deny contains msg if {
	contract != null
	some name, p in contract.params
	p.required
	not name in object.keys(params)
	msg := sprintf("%v requires %v", [action, name])
}

deny contains msg if {
	contract != null
	some name, value in params
	p := contract.params[name]
	not valid(p, value)
	msg := sprintf("%v does not match its contract for %v", [name, action])
}

deny contains msg if {
	action == "submit_draft"
	task != null
	not params.kind in task.submit_kinds
	msg := sprintf("the task may not submit a %v", [params.kind])
}

valid(p, v) if {
	p.type == "text"
	is_string(v)
	count(v) <= p.max_length
}

valid(p, v) if {
	p.type == "id"
	is_string(v)
	regex.match(p.pattern, v)
}

valid(p, v) if {
	p.type == "integer"
	is_number(v)
	floor(v) == v
	v >= p.min
	v <= p.max
}

valid(p, v) if {
	p.type == "enum"
	v in p.values
}

valid(p, v) if {
	p.type == "id-list"
	is_array(v)
	count(v) <= p.max_items
	every x in v {
		is_string(x)
		regex.match(p.pattern, x)
	}
}

# AI-8.7.2. Why the directive needs the operator, whatever the action.
prov := object.get(input, "provenance", {})

escalate contains msg if {
	some name in object.get(prov, "traced_params", [])
	msg := sprintf("%v repeats text from untrusted content", [name])
}

escalate contains msg if {
	some value in object.get(prov, "unseen_ids", [])
	msg := sprintf("%v appeared in no validated response or operator request", [value])
}

escalate contains "embedded instructions appeared in this session's untrusted content" if {
	object.get(prov, "instructions_seen", false) == true
}

# Provenance the gateway could not trace counts as traced.
escalate contains "the gateway sent no provenance for the directive" if {
	not input.provenance
}

default allow := false

allow if {
	count(deny) == 0
	count(escalate) == 0
}

default needs_operator := false

needs_operator if {
	count(deny) == 0
	count(escalate) > 0
}

decision := {
	"allow": allow,
	"escalate": needs_operator,
	"reasons": array.concat(sort(deny), sort(escalate)),
}
