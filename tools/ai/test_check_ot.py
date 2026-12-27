"""Prove check_ot.py rejects an OT governance register, charter, or AISP that breaks one of its rules.

Each case edits a copy of the register, the charter, or the AISP and runs the check on the copies.
Run from the repository root: python tools/ai/test_check_ot.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'ot.yaml': read(os.path.join(HERE, 'ot-governance.yaml')),
    'charter.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md')),
    'aisp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')),
}
CASES = {
    'a prohibited use case the charter omits': ('charter.md', '- An agent that loads keys, firmware, or models onto fleet equipment\n', ''),
    'a charter list in another order': ('ot.yaml', '  - id: OTP-1\n    text: A model that commands an aircraft, its flight controls, or its payload\n',
                                        '  - id: OTP-1\n    text: A model that commands an aircraft\n'),
    'a list the board never approved': ('ot.yaml', '  decision: AIRB-2028-004\n', '  decision: AIRB-2028-099\n'),
    'a curriculum that does not exist': ('ot.yaml', 'communicated_through: [control-system-operation,', 'communicated_through: [ot-awareness,'),
    'a criterion every flight use case matches': ('ot.yaml', '    matches: { affects_flight: true, acts: autonomous }\n', '    matches: { affects_flight: true }\n'),
    'an OT-adjacent use case unassessed': ('ot.yaml', '  - id: OTA-2028-001\n    use_case: AIUC-001\n', '  - id: OTA-2028-001\n    use_case: AIUC-002\n'),
    'a threat model record that does not exist': ('ot.yaml', 'threat-models/gate/TM-009-mission-planning-agent.json', 'threat-models/gate/TM-099-planning.json'),
    'no robustness requirements': ('ot.yaml', '    robustness: AIUC-005\n', '    robustness: AIUC-099\n'),
    'a safety determination with no delivery': ('ot.yaml', '    safety: { determination: SSA-2029-01, delivery: evidence/AI/AI-1/AI-1.8/AI-1.8.2/delivery-safety-determination-2029.md,', '    safety: { determination: SSA-2029-01, delivery: evidence/AI/AI-1/AI-1.8/AI-1.8.2/missing.md,'),
    'a registry state the inventory does not show': ('ot.yaml', '    registry: uncertified\n', '    registry: KMOD-001-v1\n'),
    'a finding citing no known risk': ('ot.yaml', 'source: ai-indirect-prompt-injection@planning-agent-mt2-prod,', 'source: ai-made-up@planning-agent-mt2-prod,'),
    'a High finding never escalated': ('ot.yaml', '          escalated: { board: 2028-12-12, isso: 2028-12-12 } }', '          }'),
    'an assessment due beyond a year': ('ot.yaml', '    reassessed: 2029-11-20\n    next_due: 2030-12-01\n    registry: uncertified\n', '    reassessed: 2029-11-20\n    next_due: 2099-06-01\n    registry: uncertified\n'),
    'a path ending at an actuator': ('ot.yaml', 'hops: [onboard detection model, operator display], ends: operator display }', 'hops: [onboard detection model, payload controls], ends: payload controls }'),
    'a path that ends nowhere': ('ot.yaml', 'hops: [mission-planning agent, agent tool gateway, operator approval queue], ends: operator approval queue }', 'hops: [mission-planning agent, agent tool gateway], ends: agent tool gateway }'),
    'a diagram missing a hop': ('aisp.md', '    G[agent tool gateway]\n', '    G[tool gateway]\n'),
    'an agent namespace that does not exist': ('ot.yaml', 'infra/kubernetes/namespaces/mt2-devtest/planning-agent.yaml]', 'infra/kubernetes/namespaces/mt2-test/planning-agent.yaml]'),
    'a boundary signed by the ISSO alone': ('ot.yaml', "  by: [ISSO, Fleet Operations' OT security lead]\n", '  by: [ISSO]\n'),
    'a gate whose data differs': ('ot.yaml', '  approval_valid_minutes: 15\n', '  approval_valid_minutes: 60\n'),
    'a gate that does not log the approver': ('ot.yaml', '  logged: [plan, plan_sha256, approver, approved_at, released_by, decided_at]\n', '  logged: [plan, released_by]\n'),
    'an AISP without the validity window': ('aisp.md', 'the approval is under 15 minutes old', 'the approval is recent'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot.py'), os.path.join(tmp, 'ot.yaml'), os.path.join(tmp, 'charter.md'), os.path.join(tmp, 'aisp.md')],
                           capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot.py'), os.path.join(tmp, 'ot.yaml'), os.path.join(tmp, 'charter.md'), os.path.join(tmp, 'aisp.md')],
                       capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
# An agent namespace whose policy reaches an operating site range is refused. The policy
# file is written outside the repository, and the register names it by absolute path.
with tempfile.TemporaryDirectory() as tmp:
    ns = os.path.join(tmp, 'agent-ns.yaml')
    with open(ns, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('apiVersion: networking.k8s.io/v1\nkind: NetworkPolicy\nmetadata: {name: allow-to-station, namespace: planning-agent}\n'
                 'spec:\n  podSelector: {}\n  policyTypes: [Egress]\n  egress:\n  - to:\n    - ipBlock: {cidr: 10.40.1.0/24}\n')
    files = dict(FILES)
    files['ot.yaml'] = files['ot.yaml'].replace('infra/kubernetes/namespaces/mt2-devtest/planning-agent.yaml]', ns.replace('\\', '/') + ']')
    for f, text in files.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot.py'), os.path.join(tmp, 'ot.yaml'), os.path.join(tmp, 'charter.md'), os.path.join(tmp, 'aisp.md')],
                       capture_output=True, text=True)
    if r.returncode == 0 or '(5)' not in r.stdout:
        failed.append('an agent namespace reaching an operating site')
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: an agent namespace reaching an operating site")
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
