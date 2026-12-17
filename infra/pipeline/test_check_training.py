"""Prove check_training.py passes the real register and rejects each broken copy.

Each case changes one thing in a deep copy of the register or the fuzz findings and must
fail for its own reason. A sound sample finding of each priority passes.
Run from the repository root: python infra/pipeline/test_check_training.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_training as ct  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
FINDINGS = yaml.safe_load(open(os.path.join(HERE, 'fuzz', 'findings.yaml'), encoding='utf-8'))
SOUND = [
    {'id': 'FZF-001', 'target': 'FZ-01', 'kind': 'sanitizer', 'found': '2028-09-02', 'reproducer': 'a' * 64,
     'approved_source_reachable': True, 'exploitability': 'Heap overflow in the frame decoder from a crafted header length',
     'priority': 'critical', 'owner': 'ML Team', 'due': '2028-09-16', 'status': 'open'},
    {'id': 'FZF-002', 'target': 'FZ-04', 'kind': 'crash', 'found': '2028-09-03', 'reproducer': 'b' * 64,
     'approved_source_reachable': False, 'exploitability': 'Null dereference only for an archive the release process never writes',
     'priority': 'moderate', 'owner': 'ML Team', 'due': '2028-11-30', 'status': 'closed',
     'disposition': {'upstream': 'Reported to the archive library', 'local_mitigation': 'The loader refuses archives with nested links'}},
    {'id': 'FZF-003', 'target': 'FZ-03', 'kind': 'hang', 'found': '2028-09-04', 'reproducer': 'c' * 64,
     'approved_source_reachable': True, 'exploitability': 'Quadratic parse time, no corruption', 'priority': 'low',
     'owner': 'ML Team', 'due': '2029-02-28', 'status': 'open'},
]


def reg_case(change):
    r = copy.deepcopy(REG)
    change(r)
    return r, FINDINGS


def finding_case(change):
    f = copy.deepcopy(SOUND)
    change(f)
    return REG, {'findings': f}


def rule(r, rid):
    return next(x for x in r['iac']['rules'] if x['id'] == rid)


CASES = {
    'a repository another team owns': (reg_case(lambda r: r['repositories'][0].update(owner='Mission Team 1')), "ML Team's"),
    'a different skipped path list': (reg_case(lambda r: r['scanned_set'].update(sast_excluded_paths='tests')), 'same paths'),
    'a different notebook export directory': (reg_case(lambda r: r['scanned_set'].update(notebook_export_dir='nb')), 'NOTEBOOK_EXPORT_DIR'),
    'a training rule left out of the strict list': (reg_case(lambda r: r['sast']['strict_rules'].remove('kestrel-ml-torch-hub')), 'must be strict'),
    'a strict rule the rules file lacks': (reg_case(lambda r: r['sast']['strict_rules'].append('kestrel-ml-unknown')), 'lacks'),
    'a strict rule tuned out': (reg_case(lambda r: r['sast']['tuning']['disabled_rules'].append(
        {'rule': 'kestrel-python-pickle', 'reason': 'noise', 'approved_by': 'Kendra Voss, ISSO', 'review_by': __import__('datetime').date(2028, 12, 31)})), 'cannot be tuned out'),
    'a tuning entry with no approver': (reg_case(lambda r: r['sast']['tuning']['accepted_findings'].append({'rule': 'bandit.B311', 'reason': 'shuffling'})), 'approver'),
    'tuning reviewed each year': (reg_case(lambda r: r['sast']['tuning'].update(review_cycle='Periodic (Annual)')), 'each quarter'),
    'an ML secret rule with no Gitleaks rule': (reg_case(lambda r: r['secret_detection']['ml_rules'].append('kestrel-comet-key')), 'Gitleaks rule'),
    'a sweep that skipped notebooks': (reg_case(lambda r: r['secret_detection']['sweeps'][0].update(notebooks_scanned=False)), 'covers notebooks'),
    'a real credential not rotated': (reg_case(lambda r: r['secret_detection']['sweeps'][0].update(findings=[{'rule': 'kestrel-mlflow-token', 'file': 'train.py', 'verdict': 'real'}])), 'rotated first'),
    'a sweep finding with no verdict': (reg_case(lambda r: r['secret_detection']['sweeps'][0].update(findings=[{'rule': 'kestrel-mlflow-token', 'file': 'train.py'}])), 'no verdict'),
    'a 14-day pin allowed 60 days': (reg_case(lambda r: r['pin_clock']['14-day'].update(days=60)), 'differs from the VPMP'),
    'a 3-day pin allowed to keep running': (reg_case(lambda r: r['pin_clock'].update({'3-day': {'days': 3}})), 'differs from the VPMP'),
    'a tier missing from the clock': (reg_case(lambda r: r['pin_clock'].pop('60-day')), 'same tiers'),
    'a plan rule with no deny': (reg_case(lambda r: r['iac']['rules'].append({'id': 'TR-10', 'rule': 'New', 'enforced_by': 'plan'})), 'deny in training.rego'),
    'a rule AISP Section 6 omits': (reg_case(lambda r: r['iac']['rules'].append({'id': 'TR-11', 'rule': 'New', 'enforced_by': 'admission'})), 'AISP Section 6'),
    'another accelerator namespace': (reg_case(lambda r: r['iac'].update(accelerator_namespaces=['experimentation-workspaces', 'mt1-portal'])), 'exactly'),
    'a deviation with no expiry': (reg_case(lambda r: r['iac'].update(deviations=[{'rule': 'TR-08', 'reason': 'capacity', 'approved_by': 'Kendra Voss, ISSO', 'approved': '2028-09-01'}])), 'expiry within 180'),
    'a deviation a year long': (reg_case(lambda r: r['iac'].update(deviations=[{'rule': 'TR-08', 'reason': 'capacity', 'approved_by': 'Kendra Voss, ISSO', 'approved': '2028-09-01', 'expires': '2029-09-01'}])), 'expiry within 180'),
    'a fuzz target on an unknown repository': (reg_case(lambda r: r['fuzz']['targets'][0].update(loader='mt1/portal')), 'registered loader'),
    'a triage table out of order': (reg_case(lambda r: r['fuzz'].update(triage=dict(reversed(list(r['fuzz']['triage'].items()))))), 'highest first'),
    'a finding with no reproducer': (finding_case(lambda f: f[0].pop('reproducer')), 'by digest'),
    'a finding with no owner': (finding_case(lambda f: f[0].pop('owner')), 'an owner'),
    'an unreachable input rated high': (finding_case(lambda f: f[1].update(priority='high', due='2028-10-01')), 'triage table gives moderate'),
    'a hang rated critical': (finding_case(lambda f: f[2].update(priority='critical', due='2028-09-10')), 'triage table gives low'),
    'a critical finding due in 60 days': (finding_case(lambda f: f[0].update(due='2028-11-01')), 'within 14 days'),
    'a closed finding with no mitigation': (finding_case(lambda f: f[1].pop('disposition')), 'local mitigation'),
    'a finding on an unknown target': (finding_case(lambda f: f[0].update(target='FZ-99')), 'known target'),
    'another signing key': (reg_case(lambda r: r['definitions'].update(signing_key='release-signing-x')), 'registered dev/test key'),
    'a missing public key': (reg_case(lambda r: r['definitions'].update(public_key='infra/crypto/signing/training.pub')), 'registered public key'),
    'an extra override allowed': (reg_case(lambda r: r['definitions']['allowed_overrides'].append('inputs.snapshot.path')), 'allowed overrides'),
    'another AI-BOM format': (reg_case(lambda r: r['ai_bom'].update(format='SPDX 3.0')), 'CycloneDX 1.6'),
    'an unregistered training identity': (reg_case(lambda r: r['credentials'].update(identity='ml-trainer')), 'workload register'),
    'a vault secret the identity is not granted': (reg_case(lambda r: r['credentials'].update(vault_secrets=['mlflow-token'])), 'vault grants'),
}

failed = []
found = ct.check(REG, FINDINGS)
print(f"{'passed' if not found else 'FAILED'}: the real register {found if found else ''}")
failed += ['the real register'] if found else []
found = ct.check(REG, {'findings': SOUND})
print(f"{'passed' if not found else 'FAILED'}: one sound finding of each kind {found if found else ''}")
failed += ['sound findings'] if found else []
for label, ((reg, findings), expect) in CASES.items():
    found = ct.check(reg, findings)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}")
    failed += [] if ok else [label]

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 2} cases behaved as expected')
