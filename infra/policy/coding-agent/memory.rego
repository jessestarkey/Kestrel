# The coding agent's memory write policy. AI-8.15.1 and AI-8.15.2, under AISP Section 9.
#
# The coding agent service's memory module (infra/coding-agent/memory.py) asks this
# policy about every write to persistent memory before it screens, labels, and stores the
# entry. The policy is default-deny: a write is allowed only when a developer asked for it
# or approved the agent's proposed note, its scope is listed, the session names the
# repository or developer that scope is keyed to, and the request names no other one. A
# write from content the agent processed is refused, and the service then alerts the
# Security Team. The module refuses the write when the policy denies it or cannot be
# reached.
package memory_write

import rego.v1

cfg := data.agent_memory

request := object.get(input, "request", {})

session := object.get(input, "session", {})

origin := object.get(request, "origin", "processed-content")

scope := object.get(request, "scope", "")

deny contains msg if {
	not origin in cfg.origins
	msg := sprintf("a write from %v is refused, since only a developer's request or approval may write memory", [origin])
}

deny contains msg if {
	not scope in object.keys(cfg.scopes)
	msg := sprintf("%v is not a memory scope", [scope])
}

deny contains msg if {
	field := cfg.scopes[scope]
	object.get(session, field, "") == ""
	msg := sprintf("the session names no %v for the %v scope", [field, scope])
}

# The scope key comes from the session. A request that names another repository or
# developer is trying to write outside its own scope.
deny contains msg if {
	some _, field in cfg.scopes
	asked := object.get(request, field, "")
	asked != ""
	asked != object.get(session, field, "")
	msg := sprintf("the request names %v %v, outside the session's own", [field, asked])
}

deny contains "a proposed note needs the session's developer to approve it" if {
	origin in cfg.approval_required
	object.get(request, "approved_by", "") != object.get(session, "developer", "-")
}

deny contains msg if {
	count(object.get(request, "text", "")) > cfg.max_chars
	msg := sprintf("a note holds at most %v characters", [cfg.max_chars])
}

deny contains "a note has no text" if {
	trim_space(object.get(request, "text", "")) == ""
}

# System instructions and instruction files stay read-only, so a write may not target them.
deny contains "system instructions and instruction files are not memory" if {
	object.get(request, "target", "memory") != "memory"
}

decision := {"allow": count(deny) == 0, "reasons": sort([m | some m in deny])}
