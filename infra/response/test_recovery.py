"""Prove the clean-state gate decides right, and that the recovery and incident ID checks
reject broken copies. RS-3.6.1, RS-3.6.2, and the CCB-2027-155 incident ID alignment.

Run from the repository root: python infra/response/test_recovery.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import restore_gate  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


BASE = {'incident': 'INC-2099-0042', 'system': 'Identity provider and directory', 'earliest_activity': '2099-03-10T12:00:00Z'}


def gate(cands, **kw):
    return restore_gate.decide({**BASE, **kw, 'candidates': cands})


r = gate([{'id': 'rp-0308', 'kind': 'veeam', 'created': '2099-03-08T02:00:00Z', 'scan': 'clean'},
          {'id': 'rp-0305', 'kind': 'veeam', 'created': '2099-03-05T02:00:00Z', 'scan': 'clean'},
          {'id': 'rp-0311', 'kind': 'veeam', 'created': '2099-03-11T02:00:00Z', 'scan': 'clean'}])
expect('the newest clean source before the activity is approved', r.get('decision') == 'restore' and r.get('source') == 'rp-0308')
expect('a source after the activity is rejected', any(x['id'] == 'rp-0311' for x in r['rejected']))
r = gate([{'id': 'rp-0310', 'kind': 'veeam', 'created': '2099-03-10T02:00:00Z', 'scan': 'clean'}])
expect('a source inside the margin is rejected, so the system is rebuilt', r.get('decision') == 'rebuild')
r = gate([{'id': 'rp-0301', 'kind': 'veeam', 'created': '2099-03-01T02:00:00Z', 'scan': 'found'},
          {'id': 'rp-0228', 'kind': 'veeam', 'created': '2099-02-28T02:00:00Z', 'scan': 'not-run'}])
expect('a source whose scan found indicators, or never ran, is rejected', r.get('decision') == 'rebuild' and len(r['rejected']) == 2)
r = gate([{'id': 'img', 'kind': 'thumb-drive', 'created': '2099-01-01T00:00:00Z', 'scan': 'clean'}])
expect('a source kind the gate cannot scan is rejected', r.get('decision') == 'rebuild')
expect('an incident key of the old form is refused', 'refused' in gate([], incident='IR-2099-0042'))
expect('a gate with no earliest activity is refused', 'refused' in restore_gate.decide({'incident': 'INC-2099-0042', 'candidates': []}))

CASES = {
    'check_recovery.py': ({'reg': os.path.join(HERE, 'recovery.yaml'), 'irp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'),
                           'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}, {
        'a gate decided after restoration starts': ('reg', "  recorded_on: The incident record, before the Contingency Plan", "  recorded_on: The incident record, after the Contingency Plan"),
        'a gate with no margin': ('reg', '  margin_hours: 24\n', '  margin_hours: 0\n'),
        'a source kind with no scan': ('reg', 'scan: "Signature verification,', 'scan: "",  note: "Signature verification,'),
        'a shallow system without its answer': ('reg', '    - { system: Vulnerability scanners, answer: "Rebuilt from the golden image, since a scanner holds no data the next scan does not recreate" }\n', ''),
        'a deep system listed as shallow': ('reg', '    - { system: Training and experimentation,', '    - { system: Evidence store, answer: x }\n    - { system: Training and experimentation,'),
        'a shorter dwell time': ('reg', '  plausible_days: 90\n', '  plausible_days: 30\n'),
        'a shorter watch': ('reg', '  days: 30\n', '  days: 14\n'),
        'a watch detection that does not exist': ('reg', '    - Recovery watch ended without a stand-down decision\n', '    - Recovery watch lapsed\n'),
        'a watch that drifts back by itself': ('reg', '  stand_down: The incident lead records the decision', '  stand_down: The watch ends at 30 days, and the incident lead may note'),
        'a CP that restores without the gate': ('cp', "no restore of a system starts until the IRP's clean-state gate approves its source", "the IRP's lead names a backup from before the compromise"),
    }),
    'check_incident_ids.py': ({'root': ROOT}, {}),
}

tmp = tempfile.mkdtemp()
try:
    srcs, cases = CASES['check_recovery.py']
    paths = {k: os.path.join(tmp, os.path.basename(v)) for k, v in srcs.items()}

    def reset():
        for k, v in srcs.items():
            open(paths[k], 'w', encoding='utf-8', newline='').write(open(v, encoding='utf-8', newline='').read().replace('\r\n', '\n'))

    def check():
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_recovery.py'), paths['reg'], paths['irp'], paths['cp']], capture_output=True, text=True)

    reset()
    r = check()
    if r.returncode:
        sys.exit('the unbroken files fail the recovery check: ' + r.stdout + r.stderr)
    for name, (which, old, new) in cases.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        expect(f'recovery check rejects {name}', check().returncode != 0)

    # The incident ID check reads a tree, so each case copies the files it reads into one.
    ids = ['infra/response/evidence-store.yaml', 'infra/response/notification.yaml', 'infra/jira/change.yaml',
           'infra/network/remote-access.yaml', 'infra/response/eradication.yaml', 'infra/splunk/detections/change-control.yaml',
           'infra/endpoint/response.yaml']
    id_cases = {
        'an evidence store that takes any number': ('infra/response/evidence-store.yaml', 'incident_pattern: "^INC-[0-9]{4}-[0-9]{4}$"', 'incident_pattern: "^INC-[0-9]+$"'),
        'a change record citing the old IR form': ('infra/jira/change.yaml', "incident_record_id: 'INC-\\d{4}-\\d{4}'", "incident_record_id: 'IR-\\d{4}-\\d{4}'"),
        'a PIM detection that misses INC keys': ('infra/splunk/detections/change-control.yaml', '^(CHG|INC)-', '^(CHG|IR)-'),
        'live response that takes any number': ('infra/endpoint/response.yaml', "incident_pattern: '^INC-\\d{4}-\\d{4}$'", "incident_pattern: '^INC-\\d+$'"),
        'a register with no pattern at all': ('infra/response/eradication.yaml', "incident_pattern: 'INC-\\d{4}-\\d{4}'", "incident_format: 'INC-\\d{4}-\\d{4}'"),
    }
    tree = os.path.join(tmp, 'tree')

    def reset_tree():
        shutil.rmtree(tree, ignore_errors=True)
        for rel in ids:
            os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, rel), os.path.join(tree, rel))

    def check_ids():
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_incident_ids.py'), tree], capture_output=True, text=True)

    reset_tree()
    r = check_ids()
    if r.returncode:
        sys.exit('the unbroken files fail the incident ID check: ' + r.stdout + r.stderr)
    for name, (rel, old, new) in id_cases.items():
        reset_tree()
        p = os.path.join(tree, rel)
        text = open(p, encoding='utf-8', newline='').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(p, 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        expect(f'incident ID check rejects {name}', check_ids().returncode != 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('Clean-state gate decisions right, and every broken recovery and incident ID copy rejected')
