"""Prove check_escrow.py passes the escrow register and rejects each broken copy. DA-3.5.4.

Each case copies the files the check reads into a temporary tree, edits one of them, and
expects the check to fail naming the rule it broke.
Run from the repository root: python infra/crypto/keys/test_check_escrow.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHECK = os.path.join(HERE, 'check_escrow.py')
FILES = ['infra/crypto/keys/escrow.yaml', 'infra/crypto/keys/separation.yaml', 'infra/crypto/keys/cmk-register.yaml',
         'infra/crypto/hsm/security-world.yaml', 'infra/backup/security.yaml',
         'tools/github/wiki/Key-Management-Plan.md', 'tools/github/wiki/Key-Escrow-and-Recovery.md']
REG = 'infra/crypto/keys/escrow.yaml'
CASES = {
    'a recovery one approver can authorize': (REG, 'approvers: [ISSM, a Tier 0 administrator]', 'approvers: [a Tier 0 administrator]', 'the approvers must be'),
    'approvers who also perform': (REG, 'performers: two administrator card holders other than either approver', 'performers: the approvers', 'the performers must be'),
    'a recovery for any reason': (REG, 'conditions: [lost, destroyed, unusable]', 'conditions: [lost, destroyed, unusable, requested]', 'lost, destroyed, or unusable'),
    'a recovery the Security Team does not hear of': (REG, '  notify: Security Team', '  notify: Platform Team', 'Security Team is told'),
    'escrow at the same site': (REG, '    escrow_site: alternate site\n    guarded_by: administrator\n    restores_by: Rebuild',
                                '    escrow_site: mission data center\n    guarded_by: administrator\n    restores_by: Rebuild', 'the same site it operates at'),
    'escrow behind one card': (REG, '    guarded_by: kek-export', '    guarded_by: issuing-ca', 'quorum of two or more'),
    'escrow behind an unknown card set': (REG, '    guarded_by: kek-export', '    guarded_by: escrow-set', 'is not in the security world'),
    'a class with no rehearsal': (REG, '    rehearsed_by: Re-importing', '    rehearsal_note: Re-importing', 'missing rehearsed_by'),
    'backup keys not escrowed': (REG, '  - id: backup-job-keys', '  - id: backup-keys', 'must be escrowed'),
    'backup settings that escrow elsewhere': ('infra/backup/security.yaml', 'is kept at the alternate site and never', 'is kept beside it and never', 'both escrow at the alternate site'),
    'a rehearsal every two years': (REG, 'cadence_days: 365', 'cadence_days: 730', 'at least each year'),
    'a key left out with no reason': (REG, '    why: Each exists only to receive an import and is regenerated for the next one\n', '', 'must say why'),
    'a KMP that does not link the runbook': ('tools/github/wiki/Key-Management-Plan.md', '[Key Escrow and Recovery](Key-Escrow-and-Recovery)', 'Key Escrow and Recovery', 'KMP Section 3'),
}


def run(edit=None):
    tmp = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.join(tmp, os.path.dirname(f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(tmp, f))
        if edit:
            path, old, new = edit
            p = os.path.join(tmp, path)
            t = open(p, encoding='utf-8', newline='').read()
            t = t.replace('\r\n', '\n')
            assert old in t, f'{path}: the case text was not found'
            open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
        return subprocess.run([sys.executable, CHECK, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)


ok = run()
assert ok.returncode == 0, ok.stdout + ok.stderr
failed = []
for name, (path, old, new, expect) in CASES.items():
    r = run((path, old, new))
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure naming "{expect}", got {r.returncode}: {r.stdout.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The key escrow check passes the register and rejects all {len(CASES)} broken copies')
