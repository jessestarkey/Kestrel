"""Prove check_restore_tests.py rejects a broken strategy or quarterly record. RC-3.2.1 and RC-3.2.2.

The strategy cases edit a copy of restore-testing.yaml. The record cases write a sample
quarter's record, and the measurements it hands to objective-validation.yaml, into a
temporary folder: a good record must pass, and each broken copy must fail for its own
reason.
Run from the repository root: python infra/backup/test_check_restore_tests.py
"""
import os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
STRAT = open(os.path.join(HERE, 'restore-testing.yaml'), encoding='utf-8').read()
script = os.path.join(HERE, 'check_restore_tests.py')
STRATEGY_CASES = {
    'a sample the baseline lacks': ('{ system: Evidence store, kind', '{ system: Evidence archive, kind', 'not a protected system'),
    # 2029-Q3 holds every 7d sample, so the case drops all three of them.
    'a quarter with no 7d sample': ("      - { system: Dev/test spokes, kind: sample, procedure: Rebuilding a dev/test spoke and its snapshots }\n"
                                    "      - { system: Ground segment configuration, kind: sample, procedure: Restoring a station's configuration to the spare, performer: Fleet Operations }\n"
                                    "      - { system: Training and experimentation, kind: sample, procedure: Restoring the training zone and a workspace }\n"
                                    "      - { system: Artifact and model registry, kind: full, procedure: Restoring Artifactory and verifying every signature }\n"
                                    "      - { system: Mission team applications and databases, kind: full, procedure: Restoring Mission Team 1's prod spoke }\n"
                                    "      - { system: Vulnerability scanners, kind: sample, procedure: Restoring a Security Center host }\n",
                                    "      - { system: Ground segment configuration, kind: sample, procedure: Restoring a station's configuration to the spare, performer: Fleet Operations }\n"
                                    "      - { system: Artifact and model registry, kind: full, procedure: Restoring Artifactory and verifying every signature }\n"
                                    "      - { system: Mission team applications and databases, kind: full, procedure: Restoring Mission Team 1's prod spoke }\n",
                                    'nothing at the 7d objective'),
    'a 4h system never restored': ('      - { system: Spoke Key Vaults, kind: sample, procedure: Recovering a deleted key and secret }\n', '', 'Spoke Key Vaults: is at the 4h objective'),
    'an export never restored': ('      - { system: Automation platform, kind: sample, procedure: Restoring the automation platform database from its dump }\n', '', 'aap-database export is never restored'),
    'a yearly full restore dropped': ('{ system: Identity provider and directory, kind: full,', '{ system: Identity provider and directory, kind: sample,', 'yearly full restore'),
    'a fleet capture without Fleet Operations': ("to the spare, performer: Fleet Operations }", "to the spare }", 'only from 2029-01-01'),
    'a skipped quarter': ('    opens: 2029-07-01\n', '    opens: 2029-10-01\n', 'does not follow'),
    'a sample with no procedure': ('procedure: Restoring an evidence container version }', 'procedure: "" }', 'no written procedure'),
    'no isolated environment': ('environment:\n  on_premises:', 'environment_old:\n  on_premises:', 'states no environment'),
}
failed = []


def run(strategy=None, records=None, measurements=None):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ)
        args = [sys.executable, script]
        if strategy is not None:
            open(os.path.join(tmp, 's.yaml'), 'w', encoding='utf-8').write(strategy)
            args.append(os.path.join(tmp, 's.yaml'))
        if records is not None:
            os.makedirs(os.path.join(tmp, 'rec'))
            yaml.safe_dump(records, open(os.path.join(tmp, 'rec', f"{records['quarter']}.yaml"), 'w', encoding='utf-8'))
            yaml.safe_dump({'measurements': measurements}, open(os.path.join(tmp, 'v.yaml'), 'w', encoding='utf-8'))
            env.update(RESTORE_RECORDS=os.path.join(tmp, 'rec'), RESTORE_VALIDATION=os.path.join(tmp, 'v.yaml'))
        return subprocess.run(args, capture_output=True, text=True, env=env)


for name, (old, new, expect) in STRATEGY_CASES.items():
    assert STRAT.count(old) == 1, f'{name}: the case no longer matches restore-testing.yaml'
    r = run(strategy=STRAT.replace(old, new))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))

# A good 2028-Q4 record, one restore per sample, each handed to the validation register.
q4 = yaml.safe_load(STRAT)['quarters'][0]
restores, meas = [], []
for i, smp in enumerate(q4['samples']):
    mid = f'M-T{i}'
    restores.append({'system': smp['system'], 'procedure': smp['procedure'], 'procedure_author': 'Lena Marsh', 'performer': 'Owen Pritchard',
                     'environment': 'isolated', 'elapsed': 120, 'data_lost': 10, 'checks_passed': True, 'improvised_steps': [], 'measurement': mid})
    meas.append({'id': mid, 'system': smp['system'], 'elapsed': 120, 'data_lost': 10})
good = {'quarter': '2028-Q4', 'restores': restores}
r = run(records=good, measurements=meas)
ok = r.returncode == 0
failed += [] if ok else ['the good record']
print(f"{'passed' if ok else 'FAILED'}: a good quarterly record" + ('' if ok else '\n' + r.stdout + r.stderr))


def broken(change):
    rec = yaml.safe_load(yaml.safe_dump(good))
    m = yaml.safe_load(yaml.safe_dump(meas))
    change(rec, m)
    return rec, m


RECORD_CASES = {
    'a sampled system left unrestored': (lambda rec, m: rec['restores'].pop(), 'was sampled but not restored'),
    'a restore by its procedure\'s author': (lambda rec, m: rec['restores'][0].update(performer='Lena Marsh'), "procedure's own author"),
    'a restore into production': (lambda rec, m: rec['restores'][1].update(environment='production'), 'isolated environment'),
    'a restore off its procedure': (lambda rec, m: rec['restores'][2].update(procedure='Whatever worked'), 'named procedure'),
    'a measurement that differs': (lambda rec, m: m[0].update(elapsed=60), 'missing or differs'),
    'an improvised step with no defect': (lambda rec, m: rec['restores'][0].update(improvised_steps=[{'step': 'Reset the DSRM password by hand'}]), 'names no defect'),
}
for name, (change, expect) in RECORD_CASES.items():
    rec, m = broken(change)
    r = run(records=rec, measurements=m)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} cases went wrong')
print(f'{len(STRATEGY_CASES) + len(RECORD_CASES)} broken cases rejected, each for its own reason, and a good record passed')
