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
    'a plan rule with no deny': (reg_case(lambda r: r['iac']['rules'].append({'id': 'TR-98', 'rule': 'New', 'enforced_by': 'plan'})), 'deny in training.rego'),
    'a rule AISP Section 6 omits': (reg_case(lambda r: r['iac']['rules'].append({'id': 'TR-99', 'rule': 'New', 'enforced_by': 'admission'})), 'AISP Section 6'),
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
    'a cluster that keeps a node': (reg_case(lambda r: r['environments'].update(min_nodes=1)), 'min_nodes is 0'),
    'a scale-down ceiling TR-10 does not hold': (reg_case(lambda r: r['environments'].update(max_idle_seconds_before_scale_down=600)), 'TR-10'),
    'an approved image by tag': (reg_case(lambda r: r['environments'].update(images=['artifactory.kestrel.mil/ml/training-base:2028.08'])), 'by digest'),
    'shared devices': (reg_case(lambda r: r['environments'].update(sharing='time-sliced')), 'whole nodes'),
    'a grant nobody justified': (reg_case(lambda r: r['access'].update(grants=[g for g in r['access']['grants'] if g['holder'] != 'ml-training'])), 'must justify it'),
    'a listed grant that does not exist': (reg_case(lambda r: r['access']['grants'].append({'holder': 'runner-mt1', 'scope': 'x', 'justification': 'y'})), 'holds nothing'),
    'a finding with no due date': (reg_case(lambda r: r['access']['findings'][0].pop('due')), 'due date'),
    'a finding past due on the demo clock': (reg_case(lambda r: r['access']['findings'][0].update(due=ct.clock_date() - __import__('datetime').timedelta(days=1))), 'must be removed'),
    'a reader role that writes': (reg_case(lambda r: r['access']['custom_roles'][0]['actions'].append('Microsoft.MachineLearningServices/workspaces/jobs/write')), 'only reads'),
    'a wildcard action': (reg_case(lambda r: r['access']['custom_roles'][1]['actions'].append('Microsoft.MachineLearningServices/workspaces/*/write')), 'wider than one'),
    'a role that changes compute': (reg_case(lambda r: r['access']['custom_roles'][1]['actions'].append('Microsoft.MachineLearningServices/workspaces/computes/write')), 'changes more than a job'),
    'an access review each year': (reg_case(lambda r: r['access']['review'].update(cadence='Periodic (Annual)')), 'twice a year'),
    'an inbound flow the register does not admit': (reg_case(lambda r: r['network'].update(inbound=[i for i in r['network']['inbound'] if i['cites'] != 'F4'])), 'does not admit it'),
    'an admitted flow no rule carries': (reg_case(lambda r: r['network']['inbound'].append({'cites': 'F27', 'from': 'stage', 'why': 'x'})), 'no NSG rule'),
    'an egress rule the register omits': (reg_case(lambda r: r['network'].update(egress=r['network']['egress'][:1])), 'through the rule base'),
    'an egress with no volume': (reg_case(lambda r: r['network']['egress'][0].pop('max_out_mib_per_hour')), 'outbound volume'),
    'a volume the detection does not hold': (reg_case(lambda r: r['network']['egress'][0].update(max_out_mib_per_hour=4096)), 'MiB an hour'),
    'pickle approved': (reg_case(lambda r: r['model_scanning']['approved_formats'].append('pickle')), 'only as safetensors'),
    'another attestation type': (reg_case(lambda r: r['model_scanning'].update(attestation_type='https://example.invalid/scan')), 'attestation type'),
    'a format exception with no approver': (reg_case(lambda r: r['model_scanning'].update(format_decisions=[{'format': 'onnx', 'decision': 'x'}])), 'recorded decision'),
    'a baseline outside the definitions': (reg_case(lambda r: r['reproducibility'].update(baseline='environment/environment-baseline.json')), 'signed manifest covers it'),
    'an install that resolves': (reg_case(lambda r: r['reproducibility'].update(install='pip install -r requirements.lock')), 'hash checking'),
    'a signer without the key': (reg_case(lambda r: r['artifact_signing'].update(signer='ml-training')), 'must hold the devtest-signing key'),
    'a run record field dropped': (reg_case(lambda r: r['run_record']['fields'].pop('launched_by')), "run_record.py's SCHEMA"),
    'a run record without what the AI-BOM needs': (reg_case(lambda r: r['run_record']['fields'].pop('task')), 'the AI-BOM requires task'),
    'a hyperparameter baseline outside the signed definitions': (reg_case(lambda r: r['hyperparameters'].update(baseline='config/hyperparameter-baseline.json')), 'signed manifest covers it'),
    'class balancing left off the halt names': (reg_case(lambda r: r['hyperparameters'].update(halt_on=['sample_weights*', 'augmentation_*'])), 'cover class_balance'),
    'a hyperparameter alert that skips the PMO ISSE': (reg_case(lambda r: r['hyperparameters'].update(alert_to=['ML Team'])), 'the ML Team and the PMO ISSE'),
    'an authorization matrix with no unauthenticated caller': (reg_case(lambda r: r['api_tests'].update(callers=[c for c in r['api_tests']['callers'] if c['id'] != 'unauthenticated'])), 'unauthenticated'),
    'a substitution no operation takes': (reg_case(lambda r: r['api_tests']['substitutions'].append({'reference': 'compute', 'with': 'Another cluster', 'expect': [403]})), 'names no operation'),
    'a fuzzing profile the template does not run': (reg_case(lambda r: r['api_tests']['fuzzing'].update(profile='Long-100')), 'FUZZAPI_PROFILE: Long-100'),
    'a permitted case with no finding': (reg_case(lambda r: r['api_tests'].update(runs=[{'date': '2099-01-01', 'trigger': 'upgrade', 'permitted': [{'case': 'job-read:outside-team'}]}])), 'no finding or owner'),
    'an audit event the source does not collect': (reg_case(lambda r: r['audit']['events'][0].update(tables=['AmlComputeJobEvent', 'AmlTrainingEvent'])), 'AmlTrainingEvent'),
    'an audit with no cancellation record': (reg_case(lambda r: r['audit'].update(events=[e for e in r['audit']['events'] if e['event'] != 'cancellation'])), 'must record cancellation'),
    'an audit event tied to no one': (reg_case(lambda r: r['audit']['events'][1].update(identity='')), 'tied to a person'),
    'a monthly audit review': (reg_case(lambda r: r['audit']['review'].update(cadence='monthly')), 'each week'),
    'a privileged operation the detection does not watch': (reg_case(lambda r: r['privileged_changes']['operations'].append('Microsoft.KeyVault/vaults/write')), 'Microsoft.KeyVault/vaults/write'),
    'a threshold file the report does not watch': (reg_case(lambda r: r['privileged_changes']['threshold_files'].append('infra/pipeline/fuzz/findings.yaml')), 'must watch and show'),
    'a change with no request never escalated': (reg_case(lambda r: r['privileged_changes'].update(escalate='The analyst notes it')), 'under the IRP'),
    'an annotation the sign job does not bind': (reg_case(lambda r: r['artifact_signing']['annotations'].append('kestrel.approver')), 'must bind kestrel.approver'),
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
