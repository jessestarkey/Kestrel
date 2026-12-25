"""Prove the ASD STIG scan decides each rule as the mapping says, and never passes an unreviewed one.

Each case runs the scan's evaluation on canned reports against the real mapping and
DISA's extracted rules, with a fixed date, so no network or clock is needed.
Run from the repository root: python infra/pipeline/scripts/test_asd_stig_scan.py
"""
import copy, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import asd_stig_scan as S  # noqa: E402

POL = os.path.join(ROOT, 'infra', 'policy', 'asd-stig')
MAPPING = yaml.safe_load(open(os.path.join(POL, 'mapping.yaml'), encoding='utf-8'))
STIG = json.load(open(os.path.join(POL, MAPPING['stig']), encoding='utf-8'))
RULE = {r['stig_id']: r['rule_id'] for r in STIG['rules']}
TODAY = dt.date(2028, 7, 18)
PROJECT = 'mt1/analyst-portal'
CLEAN_SAST = [{'scan': {'type': 'sast'}, 'vulnerabilities': []}]
SQLI = [{'scan': {'type': 'sast'}, 'vulnerabilities': [{'name': 'SQL built by concatenation', 'severity': 'High',
                                                         'identifiers': [{'type': 'cwe', 'value': '89'}]}]}]
RUNTIME = {'settings': {f'RB-{n:02d}': {'status': 'pass', 'detail': 'ok'} for n in range(1, 19)}}
failed = []


def status(results, sid):
    return next(r['status'] for r in results if r['stig_id'] == sid)


def run(sast=CLEAN_SAST, dast=(), runtime=RUNTIME, manual=(), mapping=MAPPING, today=TODAY):
    return S.evaluate(mapping, STIG, PROJECT, list(sast), list(dast), runtime, list(manual), today, ROOT)


def expect(name, results, sid, want):
    got = status(results, sid)
    print(f"{'ok' if got == want else 'WRONG'}: {name}: {sid} is {got}")
    if got != want:
        failed.append(name)


base = run()
expect('a clean SAST report clears SQL injection', base, 'APSC-DV-002540', 'not_a_finding')
expect('a CWE-89 finding opens SQL injection', run(sast=SQLI), 'APSC-DV-002540', 'open')
expect('no SAST or DAST report leaves a CWE rule unreviewed', run(sast=[]), 'APSC-DV-002540', 'not_reviewed')
expect('CWE-N spelled with its prefix still matches', run(sast=[{'vulnerabilities': [{'name': 'x', 'identifiers': [{'type': 'CWE', 'value': 'CWE-79'}]}]}]), 'APSC-DV-002490', 'open')
expect('a failed stage setting opens the cookie rule', run(runtime={'settings': dict(RUNTIME['settings'], **{'RB-14': {'status': 'fail', 'detail': 'no HttpOnly'}})}), 'APSC-DV-002210', 'open')
expect('a waived stage setting does not', run(runtime={'settings': dict(RUNTIME['settings'], **{'RB-14': {'status': 'waived', 'detail': 'HW-900'}})}), 'APSC-DV-002210', 'not_a_finding')
expect('no stage result leaves the TLS rule unreviewed', run(runtime=None), 'APSC-DV-002450', 'not_reviewed')
expect('a manual rule with no review is not reviewed', base, 'APSC-DV-000460', 'not_reviewed')
review = {'ruleId': RULE['APSC-DV-000460'], 'result': 'pass', 'status': {'label': 'accepted'}}
expect('a manual rule with an accepted review passes', run(manual=[review]), 'APSC-DV-000460', 'not_a_finding')
expect('a saved but unsubmitted review does not count', run(manual=[dict(review, status={'label': 'saved'})]), 'APSC-DV-000460', 'not_reviewed')
expect('a failed review opens the rule', run(manual=[dict(review, result='fail', status='submitted')]), 'APSC-DV-000460', 'open')
fallback = {'ruleId': RULE['APSC-DV-002540'], 'result': 'pass', 'status': 'accepted'}
expect('a reviewer decides an automated rule whose sources were not read', run(sast=[], manual=[fallback]), 'APSC-DV-002540', 'not_a_finding')
expect('a reviewer cannot clear an automated rule the scan found open', run(sast=SQLI, manual=[fallback]), 'APSC-DV-002540', 'open')
expect('a not applicable rule stays so', base, 'APSC-DV-000190', 'not_applicable')
expect('a deviation exempts the rule', base, 'APSC-DV-003030', 'exempt')
# The day after the deviation's own expiry, so the case survives each new decision.
LAPSED = MAPPING['rules']['APSC-DV-003030']['expires'] + dt.timedelta(days=1)
expect('an expired deviation does not', run(today=LAPSED), 'APSC-DV-003030', 'open')
narrow = copy.deepcopy(MAPPING)
narrow['rules']['APSC-DV-003030']['projects'] = ['mt2/signals']
expect('a deviation for another project does not', run(mapping=narrow), 'APSC-DV-003030', 'open')

# The report the release gate reads.
report = S.gitlab_report(run(sast=SQLI), MAPPING, 'v1.4.0')
sqli = [v for v in report['vulnerabilities'] if v['identifiers'][0]['value'] == 'APSC-DV-002540']
if report['scan']['type'] != 'asd_stig' or not sqli or sqli[0]['severity'] != 'Critical':
    failed.append('report')
    print('WRONG: the report must carry an open CAT I as Critical under scan type asd_stig')
else:
    print('ok: an open CAT I reaches the gate as a Critical asd_stig finding')
if any(v['identifiers'][0]['value'] == 'APSC-DV-003030' for v in report['vulnerabilities']):
    failed.append('report-exempt')
    print('WRONG: an exempt rule must not reach the gate')
unreviewed = [v for v in report['vulnerabilities'] if v['identifiers'][0]['value'] == 'APSC-DV-000460']
if not unreviewed or unreviewed[0]['severity'] != 'Critical':
    failed.append('report-unreviewed')
    print('WRONG: an unreviewed CAT I must reach the gate as Critical')
else:
    print('ok: an unreviewed CAT I reaches the gate as Critical')
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print('the scan decides every case as the mapping says')
