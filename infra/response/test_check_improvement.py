"""Prove check_improvement.py rejects exercise programs, reviews, and improvement items
that break its rules. RS-1.3.1, RS-1.3.3, RS-3.7.1, and RS-3.7.2.

Each case copies the exercises, the improvement register, and the IRP into a temporary
folder outside the repository, edits one, and runs the check on the copies. The register
holds no items yet, so the item cases first add a valid one and then break it.
Run from the repository root: python infra/response/test_check_improvement.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_improvement.py')
FILES = {'exercises.yaml': os.path.join(HERE, 'exercises.yaml'), 'improvements.yaml': os.path.join(HERE, 'improvements.yaml'),
         'irp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')}
ITEM = ('items: []\n', 'items:\n  - id: IMP-001\n    source: exercise\n    source_ref: TTX-2029-1\n    finding: Nobody could say who approves cutting the conduit at night\n'
        '    target_kind: irp-section\n    target: 5\n    owner: Security Team (ISSM)\n    opened: 2029-03-02\n    due: 2029-04-30\n    status: open\n')


def with_item(old, new):
    return ('improvements.yaml', [ITEM, ('    ' + old, '    ' + new)])


CASES = {
    'a year with no AI tabletop': ('exercises.yaml', [('    packet: SP-AI-01\n', '    packet: SP-GS-01\n')]),
    'a year without the PSO': ('exercises.yaml', [("Fleet Operations operations lead, The government AO's representative, PSO]", "Fleet Operations operations lead, The government AO's representative]")]),
    'a tabletop without the CSSP': ('exercises.yaml', [('    roles: [Incident lead, On-call security analyst, CSSP operations center, Owning team lead, ML lead', '    roles: [Incident lead, On-call security analyst, Owning team lead, ML lead')]),
    'a cycle due before it opens': ('exercises.yaml', [('    opens: 2029-06-01\n', '    opens: 2029-10-01\n')]),
    'a packet for an incident type the IRP lacks': ('exercises.yaml', [('    incident_type: AI agent misuse\n', '    incident_type: Agent gone rogue\n')]),
    'an AI packet with one incident type': ('exercises.yaml', [('    also_types: [Prompt injection]\n', '')]),
    'a packet naming a missing runbook': ('exercises.yaml', [('    runbooks: [AR-02, AR-07]\n', '    runbooks: [AR-02, AR-99]\n')]),
    'a packet naming a missing detection': ('exercises.yaml', [('Ground segment credential checked out with no reason,', 'Ground segment credential stolen,')]),
    'a review that skips severity 2': ('improvements.yaml', [('  trigger_severities: [1, 2]\n', '  trigger_severities: [1]\n')]),
    'a review slower than the IRP': ('improvements.yaml', [('  convene_within_business_days: 10\n', '  convene_within_business_days: 20\n')]),
    'a review that assigns blame': ('improvements.yaml', [('  format: blameless\n', '  format: accountable\n')]),
    'design findings kept in the Security Team': ('improvements.yaml', [('  design_findings_to: Program Office (PMO ISSE)\n', '  design_findings_to: Security Team\n')]),
    'an item from an exercise never scheduled': with_item('source_ref: TTX-2029-1', 'source_ref: TTX-2027-9'),
    'an item aimed at a missing IRP section': with_item('target: 5', 'target: 42'),
    'an item owned by a person': with_item('owner: Security Team (ISSM)', 'owner: Marcus Oyelaran'),
    'an item due before it opened': with_item('due: 2029-04-30', 'due: 2029-01-30'),
    'a closed item with no closing change': with_item('status: open', 'status: closed'),
    'an architecture finding kept by the Security Team': with_item('target_kind: irp-section\n    target: 5', 'target_kind: architecture\n    target: RS-3.2'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        for n, src in FILES.items():
            shutil.copyfile(src, os.path.join(tmp, n))

    def run():
        return subprocess.run([sys.executable, CHECK] + [os.path.join(tmp, n) for n in FILES], capture_output=True, text=True)

    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check')
    # The valid item alone must pass, so the item cases fail for the change they make.
    reset()
    p = os.path.join(tmp, 'improvements.yaml')
    text = open(p, encoding='utf-8').read().replace(*ITEM)
    open(p, 'w', encoding='utf-8').write(text)
    if run().returncode:
        sys.exit('a valid improvement item fails the check: ' + run().stdout)
    for name, (rel, edits) in CASES.items():
        reset()
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        for old, new in edits:
            assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
