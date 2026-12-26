"""Prove check.py rejects a broken IaC scanning baseline. AP-2.15.1 and AP-2.15.2.

Each case edits a copy of the baseline, the ruleset, or a scanned file, and expects the
check to fail. Run from the repository root: python infra/policy/iac/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
BASE = os.path.join(HERE, 'baseline.yaml')
RULES = os.path.join(INFRA, 'gitlab', 'sast-ruleset.toml')
KB = os.path.join('infra', 'kubernetes', 'baseline', 'kube-bench.yaml')
BACKUP = os.path.join('infra', 'kubernetes', 'confluence', 'backup.yaml')
DIS = 'disabled_rules:\n  - rule: 5400f379-a347-4bdd-a032-446465fdcc6f\n'

# (input, old text, new text)
CASES = {
    'a disabled rule with no baseline entry': ('base', DIS, 'disabled_rules:\n  - rule: 00000000-a347-4bdd-a032-446465fdcc6f\n'),
    'a baseline entry with no disabled rule': ('rules', '      value = "5400f379-a347-4bdd-a032-446465fdcc6f"', '      value = "00000000-0000-0000-0000-000000000000"'),
    'a suppression with no reason': ('base', '    reason: False positive. The volume at /tmp is the job\'s own emptyDir scratch space, not the node\'s /tmp.\n    approved_by: Kendra Voss, ISSO\n    reviewed: 2030-03-24',
                                     '    reason: ""\n    approved_by: Kendra Voss, ISSO\n    reviewed: 2030-03-24'),
    'an approver outside the Security Team': ('base', '    approved_by: Kendra Voss, ISSO\n    reviewed: 2030-03-24\n    review_by: 2030-10-31\n\ndismissed:',
                                              '    approved_by: Ruth Castellanos, chief engineer\n    reviewed: 2030-03-24\n    review_by: 2030-10-31\n\ndismissed:'),
    'a review date the clock has passed': ('base', '    approved_by: Kendra Voss, ISSO\n    reviewed: 2030-03-26\n    review_by: 2030-06-30\n\nfile_suppressions:',
                                           '    approved_by: Kendra Voss, ISSO\n    reviewed: 2030-03-26\n    review_by: 2027-06-30\n\nfile_suppressions:'),
    'an open finding with no owner': ('base', '    name: Container Running With Low UID\n    file: [infra/kubernetes/secret-rotation/rotator.yaml, infra/kubernetes/confluence/backup.yaml, infra/kubernetes/service-desk/backup.yaml]\n    owner: Platform Team\n',
                                      '    name: Container Running With Low UID\n    file: [infra/kubernetes/secret-rotation/rotator.yaml, infra/kubernetes/confluence/backup.yaml, infra/kubernetes/service-desk/backup.yaml]\n'),
    'a dismissal naming a file that does not exist': ('base', '    file: infra/landing-zone/edge/main.tf\n', '    file: infra/landing-zone/edge/gateway.tf\n'),
    'excluded paths wider than the template\'s': ('base', 'excluded_paths: "spec, test, tests, tmp"', 'excluded_paths: "spec, test, tests, tmp, infra"'),
    'blocking a severity the approval policy does not': ('base', 'blocking: [critical, high]', 'blocking: [critical, high, medium]'),
    'a suppression comment the baseline does not record': ('backup', '# kics-scan disable=b7652612-de4e-4466-a0bf-1cd81f0c6063',
                                                           '# kics-scan disable=b7652612-de4e-4466-a0bf-1cd81f0c6063,48471392-d4d0-47c0-b135-cdec95eb3eef'),
    'a recorded suppression whose comment is gone': ('kb', '# kics-scan disable=', '# kics scan disabled for '),
    'a file ignored whole': ('backup', '# kics-scan disable=b7652612-de4e-4466-a0bf-1cd81f0c6063', '# kics-scan ignore'),
}


def check(base=BASE, rules=RULES, root=None):
    cmd = [sys.executable, os.path.join(HERE, 'check.py'), base, rules] + ([root] if root else [])
    return subprocess.run(cmd, capture_output=True, text=True).returncode


assert check() == 0, 'check.py fails on the committed files'
failed = []
for name, (which, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        kw = {}
        if which in ('kb', 'backup'):
            # A scan root holding only the two suppressed files.
            for rel in (KB, BACKUP):
                os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
                shutil.copy(os.path.join(os.path.dirname(INFRA), rel), os.path.join(tmp, rel))
            path, kw['root'] = os.path.join(tmp, KB if which == 'kb' else BACKUP), tmp
        else:
            src = BASE if which == 'base' else RULES
            path = os.path.join(tmp, os.path.basename(src))
            shutil.copy(src, path)
            kw[which] = path
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches its input'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        rc = check(**kw)
    if rc == 0:
        failed.append(name)
    print(f"{'rejected' if rc else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
