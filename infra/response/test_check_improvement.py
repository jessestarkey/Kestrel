"""Prove check_improvement.py rejects exercise programs, reviews, and improvement items
that break its rules. RS-1.3.1 to RS-1.3.3, RS-3.7.1, and RS-3.7.2.

Each case copies the exercises, the improvement register, and the IRP into a temporary
folder outside the repository, edits one or two of them, and runs the check on the
copies. The item cases first add a valid item of their own and then break it, so they
never match an item the register holds or a placeholder the coordinator fills.
Run from the repository root: python infra/response/test_check_improvement.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_improvement.py')
FILES = {'exercises.yaml': os.path.join(HERE, 'exercises.yaml'), 'improvements.yaml': os.path.join(HERE, 'improvements.yaml'),
         'irp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')}
ANCHOR = 'items:\n'
ITEM = ('items:\n  - id: IMP-900\n    source: exercise\n    source_ref: TTX-2029-1\n    finding: Nobody could say who approves cutting the conduit at night\n'
        '    target_kind: irp-section\n    target: 2\n    owner: IT Operations\n    opened: 2099-03-02\n    due: 2099-04-30\n    status: open\n')


def with_item(*pairs, also=None):
    item = ITEM
    for old, new in pairs:
        assert item.count(old) == 1, old
        item = item.replace(old, new)
    return [('improvements.yaml', [(ANCHOR, item)])] + (also or [])


def one(rel, edits):
    return [(rel, edits)]


CASES = {
    'a year with no AI tabletop': one('exercises.yaml', [('    packet: SP-AI-01\n    opens: 2029-06-01\n', '    packet: SP-GS-01\n    opens: 2029-06-01\n')]),
    'a year without the PSO': one('exercises.yaml', [("Fleet Operations operations lead, The government AO's representative, PSO]\n    held: 2029-03-19", "Fleet Operations operations lead, The government AO's representative]\n    held: 2029-03-19")]),
    'a tabletop without the CSSP': one('exercises.yaml', [('    roles: [Incident lead, On-call security analyst, CSSP operations center, Owning team lead, ML lead, Use case owner, Program counsel]\n    held: 2029-09-17', '    roles: [Incident lead, On-call security analyst, Owning team lead, ML lead, Use case owner, Program counsel]\n    held: 2029-09-17')]),
    'a cycle due before it opens': one('exercises.yaml', [('    opens: 2029-06-01\n', '    opens: 2029-10-01\n')]),
    'a packet for an incident type the IRP lacks': one('exercises.yaml', [('    incident_type: AI agent misuse\n', '    incident_type: Agent gone rogue\n')]),
    'an AI packet with one incident type': one('exercises.yaml', [('    also_types: [Prompt injection]\n', '')]),
    'a packet naming a missing runbook': one('exercises.yaml', [('    runbooks: [AR-02, AR-07]\n', '    runbooks: [AR-02, AR-99]\n')]),
    'a packet naming a missing detection': one('exercises.yaml', [('Ground segment credential checked out with no reason,', 'Ground segment credential stolen,')]),
    # RS-1.3.2. The functional exercise.
    'a functional exercise outside the exercise environment': one('exercises.yaml', [('  environment: The exercise environment\n', '  environment: ML Prod\n')]),
    'a functional exercise operating a tool the catalog lacks': one('exercises.yaml', [('  tools: [splunkes, soar, jsm, paging, mdxdr, veeam]\n', '  tools: [splunkes, soar, jsm, paging, mdxdr, veeam, pagerduty]\n')]),
    'a related plan owner the roster lacks': one('exercises.yaml', [('role: Restore team,', 'role: Restore crew,')]),
    'a functional cycle without the recovery coordinator': one('exercises.yaml', [('Owning team lead, Recovery coordinator, Restore team, Authority to declare fallback and activate the alternate site, Fleet operations authority]\n    held: 2029-04-04', 'Owning team lead, Restore team, Authority to declare fallback and activate the alternate site, Fleet operations authority]\n    held: 2029-04-04')]),
    'the fleet joining the functional exercise live': one('exercises.yaml', [('  fleet_participation: simulator\n', '  fleet_participation: live\n')]),
    'no handoff into the Contingency Plan': one('exercises.yaml', [('to: CP Section 3,', 'to: IRP Section 5,'), ('to: CP Section 5,', 'to: IRP Section 5,')]),
    'a handoff into a section the plan lacks': one('exercises.yaml', [('to: CP Section 3,', 'to: CP Section 30,')]),
    'a functional packet running a playbook for another runbook': one('exercises.yaml', [('    playbooks: [PB-CR-02, PB-CR-05]\n', '    playbooks: [PB-CR-02, PB-CR-01]\n')]),
    'a functional packet with no seeded injects': one('exercises.yaml', [('    seeded:\n', '    seeded: []\n    unseeded:\n')]),
    'a year with no functional exercise': one('exercises.yaml', [('    due: 2029-12-31\n', '    due: 2030-12-31\n')]),
    # RS-3.7.1. The review.
    'a review that skips severity 2': one('improvements.yaml', [('  trigger_severities: [1, 2]\n', '  trigger_severities: [1]\n')]),
    'a review slower than the IRP': one('improvements.yaml', [('  convene_within_business_days: 10\n', '  convene_within_business_days: 20\n')]),
    'a review that assigns blame': one('improvements.yaml', [('  format: blameless\n', '  format: accountable\n')]),
    'design findings kept in the Security Team': one('improvements.yaml', [('  design_findings_to: Program Office (PMO ISSE)\n', '  design_findings_to: Security Team\n')]),
    # RS-1.3.3 and RS-3.7.2. The items.
    'an item from an exercise never scheduled': with_item(('source_ref: TTX-2029-1', 'source_ref: TTX-2027-9')),
    'an item aimed at a missing IRP section': with_item(('target: 2\n', 'target: 42\n')),
    'an item owned by a person': with_item(('owner: IT Operations', 'owner: Marcus Oyelaran')),
    'an item due before it opened': with_item(('due: 2099-04-30', 'due: 2099-01-30')),
    'a closed item with no closing change': with_item(('status: open', 'status: closed')),
    'an architecture finding kept by another team': with_item(('target_kind: irp-section\n    target: 2', 'target_kind: architecture\n    target: RS-3.2')),
    'a pending opened date once its exercise is held': with_item(
        ('source_ref: TTX-2029-1', 'source_ref: FX-2029-1'), ('opened: 2099-03-02', 'opened: DATE-PENDING'),
        also=[('exercises.yaml', [('    performed: true\n', '    performed: true\n    held: 2029-03-10\n')])]),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        for n, src in FILES.items():
            shutil.copyfile(src, os.path.join(tmp, n))

    def run():
        return subprocess.run([sys.executable, CHECK] + [os.path.join(tmp, n) for n in FILES], capture_output=True, text=True)

    def edit(rel, edits, name):
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        for old, new in edits:
            assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    # The valid item alone must pass, so the item cases fail for the change they make.
    reset()
    edit('improvements.yaml', [(ANCHOR, ITEM)], 'the valid item')
    r = run()
    if r.returncode:
        sys.exit('a valid improvement item fails the check: ' + r.stdout)
    for name, changes in CASES.items():
        reset()
        for rel, edits in changes:
            edit(rel, edits, name)
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
