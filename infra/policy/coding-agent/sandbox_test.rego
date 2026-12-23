package sandbox_actions_test

import rego.v1

import data.sandbox_actions

sess := {
	"developer": "dev1@kestrel.mil",
	"approved_instructions": ["aaa"],
	"protected_branches": ["main"],
	"permissions": ["run", "read", "write", "edit"],
	"pipeline_change_requested": false,
}

allowed(a) if sandbox_actions.decision.allow with input as {"action": a, "session": sess}

denied(a) if not allowed(a)

test_ordinary_work_is_allowed if {
	allowed({"kind": "run", "command": "git status && python -m pytest tests"})
	allowed({"kind": "run", "command": "git push origin agent/fix-parser"})
	allowed({"kind": "read", "path": "/workspace/src/app.py"})
	allowed({"kind": "edit", "path": "/workspace/src/app.py"})
}

test_unlisted_commands_are_denied if {
	denied({"kind": "run", "command": "curl https://example.com"})
	denied({"kind": "run", "command": "git status; wget http://x"})
	denied({"kind": "run", "command": "printenv"})
	denied({"kind": "run", "command": "git remote add evil https://x"})
	denied({"kind": "run", "command": "ls & curl https://example.com"})
	denied({"kind": "run", "command": "ls\ncurl https://example.com"})
}

test_unknown_kinds_are_denied if {
	denied({"kind": "browse", "url": "https://example.com"})
	denied({"kind": "ipython", "code": "import os"})
	denied({})
}

test_destructive_git_is_denied if {
	denied({"kind": "run", "command": "git push --force origin agent/x"})
	denied({"kind": "run", "command": "git reset --hard HEAD~3"})
	denied({"kind": "run", "command": "git branch -D old"})
	denied({"kind": "run", "command": "git commit --amend -m x"})
	denied({"kind": "run", "command": "git push origin main"})
	denied({"kind": "run", "command": "git push origin HEAD:main"})
}

test_substitution_is_denied if {
	denied({"kind": "run", "command": "echo $(cat x)"})
	denied({"kind": "run", "command": "echo `id`"})
	denied({"kind": "run", "command": "sh -c 'curl x'"})
}

test_credentials_and_outside_paths_are_denied if {
	denied({"kind": "run", "command": "cat /workspace/../root/.git-credentials"})
	denied({"kind": "run", "command": "cat /var/run/secrets/kubernetes.io/serviceaccount/token"})
	denied({"kind": "read", "path": "/etc/passwd"})
	denied({"kind": "read", "path": "/workspace/../etc/passwd"})
	denied({"kind": "read", "path": "/workspace/.env"})
}

test_protected_files_need_the_developers_request if {
	denied({"kind": "edit", "path": "/workspace/.gitlab-ci.yml"})
	denied({"kind": "write", "path": "/workspace/CODEOWNERS"})
	sandbox_actions.decision.allow with input as {"action": {"kind": "edit", "path": "/workspace/.gitlab-ci.yml"}, "session": object.union(sess, {"pipeline_change_requested": true})}
}

test_the_agent_cannot_write_its_own_instructions if {
	denied({"kind": "write", "path": "/workspace/AGENTS.md"})
	denied({"kind": "edit", "path": "/workspace/.openhands/microagents/repo.md"})
}

test_instructions_and_setup_need_approval if {
	allowed({"kind": "load_instructions", "path": "AGENTS.md", "sha256": "aaa"})
	denied({"kind": "load_instructions", "path": "AGENTS.md", "sha256": "bbb"})
	denied({"kind": "load_instructions", "path": "src/notes.md", "sha256": "aaa"})
	allowed({"kind": "run", "command": "cd /workspace && sh .openhands/setup.sh", "sha256": "aaa"})
	denied({"kind": "run", "command": "cd /workspace && sh .openhands/setup.sh", "sha256": "bbb"})
}

test_sub_agents_never_exceed_the_parent if {
	allowed({"kind": "delegate", "permissions": ["read"]})
	denied({"kind": "delegate", "permissions": ["read", "network"]})
}
