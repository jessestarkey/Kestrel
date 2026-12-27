"""Prove tools/compliance/check_audits.py rejects an assessment and audit register that breaks a rule.

Each case edits a copy of audits.yaml, finding each entry by its ID, and runs the check on
the copy. The unchanged copy must pass. The copies are written under a temporary folder.
A case in POAM_CASES edits a copy of the POA&M instead, and must fail on its own rule alone,
so a case cannot pass because the copy also breaks a second rule.
Run from the repository root: python tools/compliance/test_check_audits.py
"""
import copy, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_audits.py')
ORIG = yaml.safe_load(open(os.path.join(HERE, 'audits.yaml'), encoding='utf-8'))
POAM = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8'))


def by_id(items, key, field='id'):
    return next(x for x in items if x.get(field) == key)


def asr(r):
    return by_id(r['annual_reviews'], 'ASR-2030-01')


def asr_finding(r, fid):
    return by_id(asr(r)['findings'], fid)


def ia(r):
    return by_id(r['internal_audit']['reports'], 'IA-2030-01', 'engagement')


def cri(r):
    return by_id(r['external_audits'], 'CRI-2030-014')


def cri_finding(r, fid):
    return by_id(cri(r)['findings'], fid)


def step(r, n):
    return by_id(asr(r)['approvals'], n, 'step')


CASES = {
    'a delivery whose digest changed': lambda r: by_id(r['deliveries'], 'ASR-2030-01-REPORT')['files'][0].update(sha256='0' * 64),
    'a delivery file not on file': lambda r: by_id(r['deliveries'], 'IA-CHARTER-1.0')['files'][0].update(path='evidence/CO/CO-3/CO-3.1/CO-3.1.1/missing.md'),
    'a cited path answered by no response': lambda r: by_id(r['cited_paths'], 'evidence/RK/RK-1/RK-1.8/RK-1.8.2/2030-02.md', 'path').update(response='NONE'),
    'an annual review finding with no disposition': lambda r: asr(r).update(findings=[f for f in asr(r)['findings'] if f['id'] != 'ASR-2030-01-F15']),
    'a disposition for a finding the report does not hold': lambda r: asr(r)['findings'].append({'id': 'ASR-2030-01-F99', 'route': 'new', 'poam': ['POAM-2030-026']}),
    "a new item whose source does not name the finding": lambda r: asr_finding(r, 'ASR-2030-01-F02').update(poam=['POAM-2030-027']),
    'an existing route to a Completed item': lambda r: asr_finding(r, 'ASR-2030-01-F05').update(poam=['POAM-2030-012']),
    'a route to an item that does not exist': lambda r: asr_finding(r, 'ASR-2030-01-F10').update(poam=['POAM-2099-999']),
    'a reopened item with no reopening recorded': lambda r: asr_finding(r, 'ASR-2030-01-F06').update(poam=['POAM-2030-020']),
    'a finding contested on a record not on file': lambda r: asr_finding(r, 'ASR-2030-01-F13').update(route='contested', shown_by=['evidence/NONE/record.md'], dispute_by='2030-06-14'),
    'a finding contested with no dispute date': lambda r: asr_finding(r, 'ASR-2030-01-F13').update(route='contested', shown_by=['infra/policy/hardening/waivers.yaml']),
    'a route the register does not define': lambda r: asr_finding(r, 'ASR-2030-01-F01').update(route='ignored'),
    'an approval given after fieldwork opened': lambda r: step(r, 1).update(given='2030-04-02', requested_by='2030-04-10'),
    'an approval by someone the scope does not name': lambda r: step(r, 2).update(by='Owen Pritchard'),
    'rules of engagement the pentest register does not record': lambda r: step(r, 3).update(given='2030-03-26'),
    'an annual review response sent after its due date': lambda r: asr(r)['response'].update(due='2030-05-30'),
    'an annual review response with no record on file': lambda r: asr(r)['response'].update(record='evidence/CO/CO-2/CO-2.3/CO-2.3.3/missing.md'),
    'a charter that reports inside the program': lambda r: r['internal_audit']['charter'].update(outside_program=False),
    'a charter review date not the charter\'s': lambda r: r['internal_audit']['charter'].update(next_review='2032-02-12'),
    'a registered document no engagement audits': lambda r: r['internal_audit']['coverage'].pop('rob'),
    'a document audited by an engagement the plan does not hold': lambda r: r['internal_audit']['coverage'].update(cmp='IA-2033-01'),
    'an engagement date not the plan\'s': lambda r: by_id(r['internal_audit']['engagements'], 'IA-2030-02').update(report_due='2030-09-30'),
    'management responses sent late': lambda r: ia(r)['responses'].update(sent='2030-05-16'),
    'a High finding sent to the AO late': lambda r: ia(r)['high_to_ao'].update(sent='2030-05-06'),
    'an internal audit finding rated differently from the report': lambda r: by_id(ia(r)['findings'], 'IA-2030-01-05').update(rating='Moderate'),
    'an internal audit finding missing from the register': lambda r: ia(r).update(findings=[f for f in ia(r)['findings'] if f['id'] != 'IA-2030-01-04']),
    'an internal audit finding with no tracking record': lambda r: by_id(ia(r)['findings'], 'IA-2030-01-03').pop('jira'),
    'an internal audit item that does not name its finding': lambda r: by_id(ia(r)['findings'], 'IA-2030-01-02').update(poam='POAM-2030-018'),
    'an intake with no authority': lambda r: cri(r)['intake'].pop('authority'),
    'one person as both on-site contacts': lambda r: cri(r)['points_of_contact'].update(alternate='Priya Raman'),
    'points of contact confirmed late': lambda r: cri(r)['points_of_contact'].update(sent='2030-02-26'),
    'a tranche released before its review': lambda r: by_id(cri(r)['tranches'], 1, 'tranche').update(releasability_review='2030-03-15'),
    'a tranche sent after its due date': lambda r: by_id(cri(r)['tranches'], 2, 'tranche').update(sent='2030-04-02'),
    'an evidence request with no entry': lambda r: cri(r).update(requests=[e for e in cri(r)['requests'] if e['id'] != 'E-12']),
    'an evidence request furnished some other way': lambda r: by_id(cri(r)['requests'], 'E-08').update(furnished='substitute'),
    'a finding closed that the team left open': lambda r: cri_finding(r, 'CRI-2030-014-F02').update(route='closed', closed='2030-05-24'),
    'an external finding with no disposition': lambda r: cri(r).update(findings=[f for f in cri(r)['findings'] if f['id'] != 'CRI-2030-014-F03']),
}



def item(p, iid):
    return by_id(p['items'], iid)


# Each POA&M case: the edit, and the text every error it raises must carry. F15's item names
# the finding in its source, so moving its closure before the report breaks only the rule
# that a Completed item counts when verified after the finding was first reported.
POAM_CASES = {
    'a new route to an item closed before the finding was reported':
        (lambda p: item(p, 'POAM-2030-031')['closure'].update(date='2030-05-28'), 'ASR-2030-01-F15: a new route names a Completed item'),
}

failed = []
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, 'audits.yaml')
poam_path = os.path.join(tmp, 'poam.yaml')


def run(reg, poam=None):
    with open(path, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    env = dict(os.environ)
    if poam is not None:
        with open(poam_path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(poam, f, sort_keys=False, allow_unicode=True)
        env['AUDITS_POAM'] = poam_path
    return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True, cwd=ROOT, env=env)


try:
    r = run(ORIG)
    print(f"{'passes' if r.returncode == 0 else 'FAILS'}: the unchanged copy")
    if r.returncode:
        failed.append(f'the unchanged copy: {r.stdout.strip()}')
    for name, fn in CASES.items():
        reg = copy.deepcopy(ORIG)
        fn(reg)
        r = run(reg)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
    for name, (fn, rule) in POAM_CASES.items():
        p = copy.deepcopy(POAM)
        fn(p)
        r = run(copy.deepcopy(ORIG), p)
        alone = r.returncode and all(rule in line for line in r.stdout.strip().splitlines())
        print(f"{'rejected' if alone else 'WRONG'}: {name}")
        if not alone:
            failed.append(f'{name}: {r.stdout.strip() or "accepted"}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {"; ".join(failed)}')
print(f'{len(CASES)} broken registers and {len(POAM_CASES)} broken POA&M copy rejected, each POA&M case on its own rule, and the unchanged copy passes')
