"""Prove infra/coding-agent/check.py refuses broken guardrails and credentials. AP-2.1.4 and
AP-2.1.5.

Each case copies the files the check reads into a temporary repository, breaks one, and
expects the check to fail on the rule that covers it. The unchanged copy passes.
Run from the repository root: python infra/coding-agent/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['infra/coding-agent/check.py', 'infra/coding-agent/config.toml', 'infra/coding-agent/analyzer.py', 'infra/coding-agent/credentials.yaml',
         'infra/policy/coding-agent/data.json', 'infra/policy/coding-agent/sandbox.rego', 'infra/network/ai-gateway.yaml',
         'infra/gitlab/secret-detection/gitleaks.toml', 'infra/logging/coverage.yaml']
CFG, POL, CRED, AN = FILES[1], FILES[4], FILES[3], FILES[2]
CASES = {
    'the analyzer switched off': ('(1)', CFG, 'security_analyzer = "kestrel-opa"', 'security_analyzer = ""'),
    'the browsing agent on': ('(1)', CFG, 'enable_browsing = false', 'enable_browsing = true'),
    'repository instructions loaded on their own': ('(1)', CFG, 'enable_prompt_extensions = false', 'enable_prompt_extensions = true'),
    'conversations stored on disk': ('(1)', CFG, 'file_store = "memory"', 'file_store = "local"'),
    'a sandbox on the host network': ('(1)', CFG, 'use_host_network = false', 'use_host_network = true'),
    'a sandbox image from outside Artifactory': ('(1)', CFG, 'base_container_image = "artifactory.kestrel.mil/', 'base_container_image = "docker.io/'),
    'a model key in the configuration': ('(1)', CFG, 'api_version = "2024-10-21"', 'api_version = "2024-10-21"\napi_key = "${LLM_API_KEY}"'),
    'a notebook action allowed': ('(2)', POL, '"action_kinds": ["run",', '"action_kinds": ["ipython", "run",'),
    'force pushes allowed': ('(2)', POL, '"push --force", ', ''),
    'a credential store left open': ('(2)', POL, '".git-credentials", ', ''),
    'an analyzer that asks another package': ('(3)', AN, "POLICY_PATH = '/v1/data/sandbox_actions/decision'", "POLICY_PATH = '/v1/data/coding_agent/decision'"),
    'an analyzer that fails open': ('(3)', AN, "            decision = {'allow': False, 'reasons': [UNREACHABLE]}", "            decision = {'allow': True, 'reasons': [UNREACHABLE]}"),
    'a token with the API scope': ('(4)', CRED, 'scopes: [read_repository, write_repository]', 'scopes: [api, write_repository]'),
    'a long-lived token': ('(4)', CRED, 'lifetime_minutes: 120', 'lifetime_minutes: 1440'),
    'no revocation at offboarding': ('(4)', CRED, '      offboarding: The offboarding job blocks', '      leaver: The offboarding job blocks'),
    'a model principal the gateway does not admit': ('(4)', CRED, 'gateway_principal: coding-agent', 'gateway_principal: coding-agent-2'),
    'a secret rule that does not exist': ('(4)', CRED, 'secret_rule: kestrel-agent-api-key', 'secret_rule: kestrel-agent-key'),
    'agent records from elsewhere': ('(5)', 'infra/logging/coverage.yaml', 'agent_records_from: infra/coding-agent/analyzer.py', 'agent_records_from: the framework'),
}


def run(edit=None):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        if edit:
            f, old, new = edit
            fp = os.path.join(d, f)
            t = open(fp, encoding='utf-8').read()
            assert t.count(old) == 1, f'the case no longer matches {f}: {old!r}'
            open(fp, 'w', encoding='utf-8').write(t.replace(old, new))
        return subprocess.run([sys.executable, os.path.join(d, FILES[0]), d], capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run()
if r.returncode:
    failures.append(f'the unchanged copy fails: {r.stdout}{r.stderr}')
for name, (rule, *edit) in CASES.items():
    r = run(edit)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'infra/coding-agent/check.py passes the unchanged copy and refuses all {len(CASES)} broken copies')
