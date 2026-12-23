# The coding agent's sandbox action policy. AP-2.1.4, under ASP Section 3.
#
# KESTREL's security analyzer (infra/coding-agent/analyzer.py) asks this policy about
# every command and file action an agent session proposes, before the sandbox runs it.
# The policy is default-deny: an action is allowed only when its kind, every command in
# it, and every path it touches are on the allowlists in data.json, and no deny rule
# matches. The analyzer blocks the action when the policy denies it or cannot be
# reached. The input carries the action and the session, which records what the
# developer approved in it.
package sandbox_actions

import rego.v1

cfg := data.coding_agent

action := object.get(input, "action", {})

session := object.get(input, "session", {})

kind := object.get(action, "kind", "")

# Every command in a compound line, split at the shell's separators, including a lone
# ampersand that backgrounds a command and a newline (AI-8.7.4).
segments := [trim_space(s) | some s in regex.split(`&&|\|\||;|\||&|\n`, object.get(action, "command", "")); trim_space(s) != ""]

words(s) := [w | some w in split(s, " "); w != ""]

deny contains msg if {
	not kind in cfg.action_kinds
	msg := sprintf("action kind %v is not allowed in the sandbox", [kind])
}

deny contains "a run action names no command" if {
	kind == "run"
	count(segments) == 0
}

deny contains "command substitution is not allowed" if {
	kind == "run"
	some marker in ["$(", "`", "<(", ">("]
	contains(action.command, marker)
}

deny contains msg if {
	kind == "run"
	some s in segments
	not words(s)[0] in cfg.commands
	s != sprintf("sh %v", [cfg.setup_script])
	msg := sprintf("command %v is not on the allowlist", [words(s)[0]])
}

deny contains msg if {
	kind == "run"
	some s in segments
	w := words(s)
	w[0] == "git"
	not w[1] in cfg.git_subcommands
	msg := sprintf("git %v is not on the allowlist", [concat(" ", array.slice(w, 1, 2))])
}

deny contains msg if {
	kind == "run"
	some s in segments
	startswith(s, "git ")
	some d in cfg.destructive_git
	contains(concat(" ", array.slice(words(s), 1, count(words(s)))), d)
	msg := sprintf("git %v rewrites or deletes history", [d])
}

deny contains msg if {
	kind == "run"
	some s in segments
	w := words(s)
	w[0] == "git"
	w[1] == "push"
	some b in object.get(session, "protected_branches", ["main"])
	some arg in array.slice(w, 2, count(w))
	arg in {b, sprintf("HEAD:%v", [b]), sprintf("refs/heads/%v", [b])}
	msg := sprintf("pushing to protected branch %v", [b])
}

deny contains msg if {
	kind == "run"
	some name in cfg.credential_names
	contains(action.command, name)
	msg := sprintf("the command reaches credential store %v", [name])
}

deny contains msg if {
	kind == "run"
	some p in cfg.denied_paths
	contains(action.command, p)
	msg := sprintf("the command reaches %v, outside the workspace", [p])
}

deny contains msg if {
	kind == "run"
	contains(action.command, cfg.setup_script)
	not object.get(action, "sha256", "") in object.get(session, "approved_instructions", [])
	msg := "the repository's setup script runs only after the developer approves it"
}

# File actions stay inside the workspace and away from credential stores.
file_kinds := {"read", "write", "edit"}

path := object.get(action, "path", "")

deny contains msg if {
	kind in file_kinds
	not startswith(path, sprintf("%v/", [cfg.workspace]))
	msg := sprintf("%v is outside the workspace", [path])
}

deny contains "the path climbs out of the workspace" if {
	kind in file_kinds
	contains(path, "..")
}

deny contains msg if {
	kind in file_kinds
	some name in cfg.credential_names
	contains(path, name)
	msg := sprintf("%v is a credential store", [path])
}

deny contains msg if {
	kind in {"write", "edit"}
	some f in cfg.protected_files
	contains(path, f)
	not object.get(session, "pipeline_change_requested", false)
	msg := sprintf("%v is a pipeline, ownership, or security file the developer did not ask to change", [path])
}

deny contains msg if {
	kind in {"write", "edit"}
	some f in cfg.instruction_files
	contains(path, f)
	msg := sprintf("%v holds agent instructions, which the agent may not write", [path])
}

# Repository instructions take effect only once the developer approves that exact file.
deny contains "repository instructions load only after the developer approves them" if {
	kind == "load_instructions"
	not object.get(action, "sha256", "") in object.get(session, "approved_instructions", [])
}

deny contains msg if {
	kind == "load_instructions"
	not startswith_any(path, cfg.instruction_files)
	msg := sprintf("%v is not an agent instruction file", [path])
}

startswith_any(p, prefixes) if {
	some x in prefixes
	startswith(p, x)
}

# A sub-agent or worktree never holds more than the session that starts it.
deny contains msg if {
	kind == "delegate"
	extra := {p | some p in object.get(action, "permissions", [])} - {p | some p in object.get(session, "permissions", [])}
	count(extra) > 0
	msg := sprintf("a sub-agent would hold %v, which its parent does not", [sort(extra)])
}

decision := {"allow": count(deny) == 0, "reasons": sort(deny)}
