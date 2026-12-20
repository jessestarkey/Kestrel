"""Prove the AMP reconciliation catches drift, and the variance check holds the register.

The test builds a set of exports that match the repository, in the shapes ScubaGear,
Microsoft Graph, CyberArk, and the Active Directory module write, and confirms a live run
finds nothing. Each case then breaks one export, the AMP's recorded value, or the
register, and confirms it is caught. Exports and copies are written outside the
repository, and no case depends on the demo clock's date.
Run from the repository root: python infra/identity/test_amp_reconcile.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import amp_reconcile as A

REC = A.y('infra', 'identity', 'amp-reconciliation.yaml')
VAR = yaml.safe_load(open(os.path.join(HERE, 'amp-variances.yaml'), encoding='utf-8'))
PRIV = A.y('infra', 'identity', 'privileged.yaml')
ENT = A.y('infra', 'identity', 'entitlements.yaml')
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()
failures = []


def exports():
    tiers = PRIV['tiers']
    rules = []
    for g in PRIV['entra_groups']:
        t = tiers[g['tier']]
        rules += [{'id': 'Expiration_EndUser_Assignment', 'isExpirationRequired': True, 'maximumDuration': t['max_activation'], 'RuleSource': g['group'], 'RuleSourceType': 'PIM Group'},
                  {'id': 'Approval_EndUser_Assignment', 'setting': {'isApprovalRequired': t['require_approval']}, 'RuleSource': g['group'], 'RuleSourceType': 'PIM Group'},
                  {'id': 'Expiration_Admin_Eligibility', 'isExpirationRequired': True, 'maximumDuration': t['eligible_expire_after'], 'RuleSource': g['group'], 'RuleSourceType': 'PIM Group'}]
    methods = A.y('infra', 'identity', 'tenant-baseline.yaml')['disabled_methods']
    scuba = {
        'conditional_access_policies': [{'DisplayName': 'KESTREL sessions', 'State': 'enabled', 'SessionControls': {
            'SignInFrequency': {'IsEnabled': True, 'Type': 'hours', 'Value': 8, 'FrequencyInterval': 'timeBased'},
            'PersistentBrowser': {'IsEnabled': True, 'Mode': 'never'}}}],
        'privileged_roles': [{'DisplayName': 'Privileged Role Administrator', 'RoleTemplateId': 'e8611ab8-c189-46e8-94e1-60213ab1f814', 'Rules': rules}],
        'authentication_method': [{'authentication_method_policy': {}, 'authentication_method_feature_settings':
                                   [{'Id': m, 'State': 'disabled'} for m in methods] + [{'Id': 'X509Certificate', 'State': 'enabled'}]}],
        'privileged_users': {'1': {'DisplayName': 'bg-fido2', 'roles': ['Global Administrator']},
                             '2': {'DisplayName': 'bg-cert', 'roles': ['Global Administrator']},
                             '3': {'DisplayName': 't0-pritchard', 'roles': ['Privileged Role Administrator']}},
    }
    safes = []
    for s in PRIV['cyberark']['safes']:
        safes.append({'safeName': s['name'], 'managingCPM': PRIV['cyberark']['managing_cpm'] if s.get('cpm', True) else '',
                      'numberOfDaysRetention': PRIV['cyberark']['retention_days'],
                      'members': [{'memberName': s['users'], 'permissions': {'accessWithoutConfirmation': not s['dual_control'], 'useAccounts': True}},
                                  {'memberName': s['approvers'], 'permissions': {'requestsAuthorizationLevel1': True}}]})
    pols = [{'displayName': f"Approved members of the {p['pool']} pool's bundles", 'accessPackage': {'displayName': f"VDI {p['pool'].title()} Pool"},
             'reviewSettings': {'isEnabled': True, 'expirationBehavior': 'removeAccess',
                                'schedule': {'recurrence': {'pattern': {'type': 'absoluteMonthly', 'interval': 3}}}}}
            for p in ENT['cloud_only']['packages']]
    ad = {'LockoutThreshold': 3, 'LockoutObservationWindow': {'Ticks': 9000000000, 'TotalMinutes': 15.0}}
    return {'scubagear': scuba, 'cyberark-safes': {'safes': safes}, 'assignment-policies': {'value': pols}, 'ad-password-policy': ad}


def write(ex, folder):
    os.makedirs(folder, exist_ok=True)
    for k, v in ex.items():
        with open(os.path.join(folder, REC['exports'][k]['file']), 'w', encoding='utf-8') as f:
            json.dump(v, f)


def policy(ex):
    return ex['scubagear']['conditional_access_policies'][0]['SessionControls']


def rule(ex, group, rid):
    return next(r for r in ex['scubagear']['privileged_roles'][0]['Rules'] if r['RuleSource'] == group and r['id'] == rid)


def safe(ex, name):
    return next(s for s in ex['cyberark-safes']['safes'] if s['safeName'] == name)


T0 = 'KESTREL Tier 0 Identity Administrators'
T1 = 'KESTREL IT Operations Account Administrators'
LIVE = {
    'a longer sign-in frequency': ('AMP-R-01', lambda e: policy(e)['SignInFrequency'].update(Value=12)),
    'a persistent browser': ('AMP-R-02', lambda e: policy(e)['PersistentBrowser'].update(Mode='always')),
    'a two-hour Tier 0 activation': ('AMP-R-03', lambda e: rule(e, T0, 'Expiration_EndUser_Assignment').update(maximumDuration='PT2H')),
    'a Tier 0 activation with no approval': ('AMP-R-04', lambda e: rule(e, T0, 'Approval_EndUser_Assignment')['setting'].update(isApprovalRequired=False)),
    'an eight-hour Tier 1 activation': ('AMP-R-05', lambda e: rule(e, T1, 'Expiration_EndUser_Assignment').update(maximumDuration='PT8H')),
    'permanent eligibility': ('AMP-R-06', lambda e: rule(e, T1, 'Expiration_Admin_Eligibility').update(isExpirationRequired=False)),
    'SMS turned back on': ('AMP-R-07', lambda e: e['scubagear']['authentication_method'][0]['authentication_method_feature_settings'][0].update(State='enabled')),
    'a third Global Administrator': ('AMP-R-08', lambda e: e['scubagear']['privileged_users']['3']['roles'].append('Global Administrator')),
    'a safe without the policy manager': ('AMP-R-09', lambda e: safe(e, 'KESTREL-Network').update(managingCPM='')),
    'dual control removed': ('AMP-R-10', lambda e: safe(e, 'KESTREL-HSM')['members'][0]['permissions'].update(accessWithoutConfirmation=True)),
    'a looser lockout': ('AMP-R-11', lambda e: e['ad-password-policy'].update(LockoutThreshold=5)),
    'a pool reviewed twice a year': ('AMP-R-12', lambda e: e['assignment-policies']['value'][0]['reviewSettings']['schedule']['recurrence']['pattern'].update(interval=6)),
    'a missing export': ('AMP-R-11', lambda e: e.pop('ad-password-policy')),
}

try:
    base = exports()
    folder = os.path.join(TMP, 'sound')
    write(base, folder)
    found = A.live(REC, folder)
    if found:
        failures.append(f'the matching exports report variances: {[(d["id"], f) for d, f in found]}')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'amp_reconcile.py'), '--live', folder], capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        failures.append('a clean live run exits with an error')
    ad = copy.deepcopy(base)
    ad['ad-password-policy']['LockoutObservationWindow'] = '00:15:00'
    if A.live(REC, (write(ad, os.path.join(TMP, 'adstr')) or os.path.join(TMP, 'adstr'))):
        failures.append('the observation window written as a string is not read')
    for i, (name, (det, break_it)) in enumerate(LIVE.items()):
        ex = copy.deepcopy(base)
        break_it(ex)
        f = os.path.join(TMP, f'case{i}')
        write(ex, f)
        hits = [d['id'] for d, _ in A.live(REC, f)]
        if det not in hits:
            failures.append(f'{name}: not caught as a variance on {det} ({hits})')

    # The AMP against the repository.
    if A.check(REC, VAR['variances']):
        failures.append('the committed determinations fail the change check')
    rec = copy.deepcopy(REC)
    rec['determinations'][0]['amp']['says'] = 'a sentence the AMP never had'
    if not any('stale' in e for e in A.check(rec, VAR['variances'])):
        failures.append('a determination whose sentence left the AMP is not caught')
    rec = copy.deepcopy(REC)
    rec['determinations'][0]['amp']['value'] = 12
    if not any('no open variance' in e for e in A.check(rec, VAR['variances'])):
        failures.append('the AMP and the repository disagreeing with no variance is not caught')
    var = copy.deepcopy(VAR['variances']) + [{'id': 'AMPV-2099-005', 'determination': 'AMP-R-01', 'status': 'open'}]
    if A.check(rec, var):
        failures.append('a disagreement with an open variance is still reported')

    # The variance register.
    def vrun(reg, report=None):
        p = os.path.join(TMP, 'variances.yaml')
        with open(p, 'w', encoding='utf-8') as fh:
            yaml.safe_dump(reg, fh, sort_keys=False, allow_unicode=True)
        cmd = [sys.executable, os.path.join(HERE, 'check_amp_variances.py'), p] + (['--report', report] if report else [])
        return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)

    def d(days):
        return (CLOCK + dt.timedelta(days=days)).isoformat()

    sound = copy.deepcopy(VAR)
    for v in sound['variances']:
        v.update(found=d(-5), closed=d(-2))
    new = {'id': f"AMPV-2028-{len(sound['variances']) + 1:03d}", 'determination': 'AMP-R-11', 'found': d(-3), 'run': 'monthly', 'kind': 'drift',
           'finding': 'the lockout threshold is 5, not 3', 'owner': 'Owen Pritchard', 'status': 'open'}
    sound['variances'].append(new)
    if vrun(VAR).returncode != 0 or vrun(sound).returncode != 0:
        failures.append('the committed or dated register fails the variance check')
    reg_cases = {
        'a team as owner': (lambda r: r['variances'][-1].update(owner='Platform Team'), 'named person'),
        'an unknown determination': (lambda r: r['variances'][-1].update(determination='AMP-R-99'), 'reconciliation lacks'),
        'open past the threshold': (lambda r: r['variances'][-1].update(found=d(-45)), 'without escalation'),
        'escalated early': (lambda r: r['variances'][-1].update(status='escalated', escalated={'date': d(-1), 'poam': 'POAM-2028-002'}), 'escalation is dated'),
        'escalated to a missing POA&M item': (lambda r: r['variances'][-1].update(found=d(-45), status='escalated', escalated={'date': d(-5), 'poam': 'POAM-1999-001'}), 'escalation is dated'),
        'closed with no remediation': (lambda r: r['variances'][0].pop('remediation'), 'says what closed it'),
        'out of sequence': (lambda r: r['variances'][-1].update(id='AMPV-2028-009'), 'out of sequence'),
    }
    for name, (break_it, expect) in reg_cases.items():
        r = copy.deepcopy(sound)
        break_it(r)
        res = vrun(r)
        if res.returncode == 0 or expect not in res.stdout:
            failures.append(f'{name}: not rejected as expected ({res.stdout.strip()[:200]})')
    good = copy.deepcopy(sound)
    good['variances'][-1].update(found=d(-45), status='escalated', escalated={'date': d(-5), 'poam': 'POAM-2028-002'})
    if vrun(good).returncode != 0:
        failures.append('a variance escalated after the threshold to a real POA&M item is rejected')
    rep = os.path.join(TMP, 'report.md')
    ex = copy.deepcopy(base)
    ex['ad-password-policy']['LockoutThreshold'] = 5
    write(ex, os.path.join(TMP, 'drift'))
    with open(rep, 'w', encoding='utf-8') as fh:
        fh.write(A.report(REC, A.live(REC, os.path.join(TMP, 'drift')), 'test'))
    if vrun(sound, rep).returncode != 0:
        failures.append('a report whose variance is registered is rejected')
    if 'the register lacks' not in vrun(VAR, rep).stdout:
        failures.append('a report variance missing from the register is not caught')
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'the reconciliation catches all {len(LIVE)} drifted exports and the change check cases, and the variance check rejects {len(reg_cases)} broken registers')
