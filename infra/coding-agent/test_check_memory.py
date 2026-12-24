"""Prove infra/coding-agent/check_memory.py passes the real register and refuses each broken
copy. AI-8.15.1 to AI-8.15.3.

Each case copies the files the check reads into a temporary directory outside the
repository, breaks one, and expects the check to fail on the rule that covers it.
Run from the repository root: python infra/coding-agent/test_check_memory.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = 'infra/coding-agent/check_memory.py'
REG, IDX, POL, MOD = 'infra/coding-agent/memory.yaml', 'infra/coding-agent/memory-index.json', 'infra/policy/coding-agent/data.json', 'infra/coding-agent/memory.py'
AG, KEYS, SVC, LOG = 'infra/identity/agents.yaml', 'infra/crypto/keys/cmk-register.yaml', 'infra/network/service-integration.yaml', 'infra/logging/schema.yaml'
DET, AISP, BOARD, CAT = 'infra/splunk/detections/agent-memory.yaml', 'tools/github/wiki/AI-ML-Security-Plan.md', 'tools/ai/board.yaml', 'tools/ai/catalog.yaml'
FILES = [CHECK, REG, IDX, POL, MOD, AG, KEYS, SVC, LOG, DET, AISP, BOARD, CAT]
CASES = {
    'an agent with no memory entry': ('(1)', REG, '  - agent: alert-triage\n    memory: none\n', ''),
    'the planning agent keeping persistent memory': ('(1)', REG, '  - agent: planning-agent\n    memory: session', '  - agent: planning-agent\n    memory: persistent\n    approved_by: AIRB-2027-007'),
    'persistent memory on another use case': ('(1)', REG, '    approved_by: AIRB-2027-004', '    approved_by: AIRB-2027-007'),
    'an index without its key': ('(2)', IDX, '"keyVaultKeyName": "agent-memory"', '"keyVaultKeyName": "aks-disks"'),
    'a key with no consumer': ('(2)', KEYS, '    consumers: [agent-memory]\n', ''),
    'a label field the index lacks': ('(3)', IDX, '    { "name": "trust", "type": "Edm.String", "filterable": true, "retrievable": true },\n', ''),
    'a seal that leaves out the trust level': ('(3)', MOD, "'written', 'confirmed', 'trust', 'content_sha256']", "'written', 'confirmed', 'content_sha256']"),
    'a policy that admits processed content': ('(4)', POL, '"origins": ["developer-request", "developer-approved"]', '"origins": ["developer-request", "developer-approved", "processed-content"]'),
    'a policy with a larger note size': ('(4)', POL, '"max_chars": 2000', '"max_chars": 20000'),
    'processed content that does not alert': ('(4)', REG, 'processed-content: { allowed: false, alert: true }', 'processed-content: { allowed: false }'),
    'memory turned on with the condition open': ('(5)', REG, '  enabled: false', '  enabled: true'),
    'a pattern that does not compile': ('(6)', REG, "      - '(?i)--no-verify\\b'", "      - '(?i)--no-verify(\\b'"),
    'a screen that fails open': ('(6)', REG, '    fail: closed', '    fail: open'),
    'a record the schema lacks': ('(7)', LOG, 'session-resumed, memory-write, memory-recall]', 'session-resumed, memory-write]'),
    'no detection for processed content': ('(7)', DET, 'action=memory-write memory_origin=processed-content', 'action=memory-write'),
    'an AISP with another retention': ('(8)', AISP, '| 180 days from the last confirmation, and deleted when the developer', '| 90 days from the last confirmation, and deleted when the developer'),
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
            t = open(fp, encoding='utf-8', newline='').read().replace('\r\n', '\n')
            assert t.count(old) == 1, f'the case no longer matches {f}: {old!r}'
            open(fp, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
        return subprocess.run([sys.executable, os.path.join(d, CHECK), d], capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run()
if r.returncode:
    failures.append(f'the unchanged copy fails: {r.stdout}{r.stderr}')
for name, (rule, *edit) in CASES.items():
    r = run(edit)
    ok = r.returncode == 1 and rule in r.stdout
    print(f"{'ok' if ok else 'WRONG'}: refuses {name}")
    if not ok:
        failures.append(f'{name}: {r.stdout}{r.stderr}')
if failures:
    print(*failures, sep='\n')
    sys.exit(1)
print(f'{len(CASES)} broken copies refused, and the real register passes')
