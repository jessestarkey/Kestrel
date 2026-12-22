"""Check the coding agent's guardrails and credentials. AP-2.1.4 and AP-2.1.5.

The rules, from the AP-2.1 design and ASP Section 3:
  (1) The configuration names KESTREL's analyzer with confirmation mode on, turns off the
      browsing agent, Jupyter, and automatic repository instructions, keeps
      conversations in memory, gives the sandbox no host network and an Artifactory
      image, and sends model calls to the AI gateway with no key.
  (2) The sandbox action policy allows no browsing or notebook action, blocks force
      pushes, hard resets, and history rewrites, denies every credential store the register
      names,
      and treats every repository instruction file and the setup script as instructions.
  (3) The analyzer asks the policy package the rego file declares, and refuses an action
      when the policy cannot be reached, writing a blocked agent record.
  (4) Every credential names its issuer, its scope, a lifetime of two hours or less, and
      its revocation at session end, on exposure, and at offboarding. The GitLab token
      carries no API scope. The model token's principal is one the AI gateway admits for
      the coding agent. The secret scanning rule the register names exists.
  (5) The logging register names the analyzer as the source of the coding agent's agent
      records.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/coding-agent/check.py [root]
"""
import importlib.util, json, os, re, sys, tomllib

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
cfg = tomllib.load(open(p('infra', 'coding-agent', 'config.toml'), 'rb'))
pol = json.load(open(p('infra', 'policy', 'coding-agent', 'data.json'), encoding='utf-8'))['coding_agent']
rego = open(p('infra', 'policy', 'coding-agent', 'sandbox.rego'), encoding='utf-8').read()
creds = yaml.safe_load(open(p('infra', 'coding-agent', 'credentials.yaml'), encoding='utf-8'))
gw = yaml.safe_load(open(p('infra', 'network', 'ai-gateway.yaml'), encoding='utf-8'))
leaks = tomllib.load(open(p('infra', 'gitlab', 'secret-detection', 'gitleaks.toml'), 'rb'))
cov = yaml.safe_load(open(p('infra', 'logging', 'coverage.yaml'), encoding='utf-8'))
errors = []

# (1) The configuration.
want = {('security', 'security_analyzer'): 'kestrel-opa', ('security', 'confirmation_mode'): True,
        ('agent', 'enable_browsing'): False, ('agent', 'enable_jupyter'): False, ('agent', 'enable_prompt_extensions'): False,
        ('core', 'file_store'): 'memory', ('sandbox', 'use_host_network'): False}
for (sec, key), val in want.items():
    if cfg.get(sec, {}).get(key) != val:
        errors.append(f'(1) [{sec}] {key} must be {json.dumps(val)}')
if not str(cfg.get('sandbox', {}).get('base_container_image', '')).startswith('artifactory.kestrel.mil/'):
    errors.append('(1) the sandbox image comes from Artifactory')
llm = cfg.get('llm', {})
if any('key' in k for k in llm) or gw['gateway']['name'] not in str(llm.get('base_url', '')):
    errors.append('(1) model calls go to the AI gateway, with no key in the configuration')

# (2) The policy data.
if {'browse', 'ipython', 'browse_interactive', 'run_ipython'} & set(pol['action_kinds']):
    errors.append('(2) the policy allows a browsing or notebook action')
for d in ('push --force', 'push -f', 'reset --hard', 'commit --amend', 'filter-branch', 'branch -D'):
    if d not in pol['destructive_git']:
        errors.append(f'(2) the policy does not block git {d}')
for path in creds.get('denied_stores') or []:
    if not any(n in path for n in pol['credential_names']):
        errors.append(f'(2) the policy does not deny the credential path {path}')
if not {'AGENTS.md', '.openhands/'} <= set(pol['instruction_files']) or not pol['setup_script'].startswith('.openhands/'):
    errors.append('(2) repository instruction files and the setup script are treated as instructions')

# (3) The analyzer.
pkg = re.search(r'^package (\w+)', rego, re.M)
spec = importlib.util.spec_from_file_location('analyzer', p('infra', 'coding-agent', 'analyzer.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
if not pkg or mod.POLICY_PATH != f'/v1/data/{pkg.group(1)}/decision':
    errors.append('(3) the analyzer asks a policy package the rego file does not declare')


class Log:
    def __init__(self):
        self.records = []

    def agent(self, action, result, **fields):
        self.records.append(dict(action=action, result=result, **fields))


def down(*_):
    raise OSError('unreachable')


log = Log()
session = {'id': 's-1', 'developer': 'dev1@kestrel.mil', 'delegation': ['dev1@kestrel.mil', 'coding-agent'], 'trace_id': 'a' * 32}
d = mod.Analyzer('http://opa', log, transport=down).decide({'kind': 'run', 'command': 'git status'}, session)
if d['allow'] or not log.records or log.records[-1].get('disposition') != 'blocked' or mod.Analyzer.rate(d) != 'HIGH':
    errors.append('(3) the analyzer must refuse and record an action when the policy cannot be reached')

# (4) The credentials.
rules = {r['id'] for r in leaks.get('rules', [])}
admitted = {c['principal'] for c in gw['callers'] if c['application'] == 'coding-agent'}
for c in creds.get('credentials') or []:
    cid = c.get('id', '?')
    rv = c.get('revoked') or {}
    if not c.get('issued_by') or not c.get('scope') or not all(rv.get(k) for k in ('session_end', 'exposure', 'offboarding')):
        errors.append(f'(4) {cid}: names its issuer, its scope, and its revocation at session end, on exposure, and at offboarding')
    if not isinstance(c.get('lifetime_minutes'), int) or c['lifetime_minutes'] > 120:
        errors.append(f'(4) {cid}: lives two hours or less')
    if set(c.get('scopes') or []) - {'read_repository', 'write_repository'}:
        errors.append(f'(4) {cid}: carries scopes beyond reading and writing the repository')
    if 'gateway_principal' in c and c['gateway_principal'] not in admitted:
        errors.append(f'(4) {cid}: the AI gateway does not admit {c["gateway_principal"]} for the coding agent')
if creds.get('secret_rule') not in rules:
    errors.append(f'(4) secret scanning has no rule {creds.get("secret_rule")}')

# (5) The agent records.
if (cov['applications'].get('coding-agent') or {}).get('agent_records_from') != 'infra/coding-agent/analyzer.py':
    errors.append("(5) the logging register must name the analyzer as the coding agent's record source")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Coding agent: analyzer {cfg['security']['security_analyzer']} on every action, {len(pol['commands'])} allowed commands, "
      f"{len(pol['destructive_git'])} blocked git operations, and {len(creds['credentials'])} credentials, none in the sandbox")
