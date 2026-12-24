"""Prove check_vendor_apis.py passes the real register and rejects each broken copy.

Run from the repository root: python tools/ai/test_check_vendor_apis.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_vendor_apis as cv  # noqa: E402

REAL = cv.load_all()


def api(d):
    return d['reg']['apis'][0]


def text(key, old, new):
    def f(d):
        assert old in d[key], old
        d[key] = d[key].replace(old, new)
    return f


CASES = {
    'a row the CCSD does not have': (lambda d: api(d)['permitted'].append({'row': 42, 'what': 'x', 'use_cases': ['AIUC-004']}), 'not a CCSD Section 2 row'),
    'a row both permitted and prohibited': (lambda d: api(d)['prohibited'].append(3), 'both permitted and prohibited'),
    'raw collection allowed': (lambda d: api(d)['prohibited'].remove(1), 'always prohibited'),
    'a row sent by a use case on another model': (lambda d: api(d)['permitted'][0]['use_cases'].append('AIUC-001'), 'not a current use case on this API'),
    'a use case that sends nothing on record': (lambda d: api(d).update(permitted=[p for p in api(d)['permitted'] if 'AIUC-006' not in p['use_cases']]), 'AIUC-006 runs on this API'),
    'a row with no DMP retention': (text('dmp', '| 14 | Security telemetry', '| 99 | Security telemetry'), "DMP's retention schedule"),
    'retrieved context left out': (lambda d: api(d).update(includes_retrieved_context=False), 'retrieved context'),
    'a commercial region': (lambda d: api(d)['terms']['regions'].append('eastus'), 'US Gov regions'),
    'provider retention allowed': (lambda d: api(d)['terms'].update(retention='30 days for abuse monitoring'), 'retains nothing'),
    'an unconfirmed retention exemption': (lambda d: next(p for p in d['providers']['open_items'] if p['id'] == 'abuse-monitoring').update(status='open'), 'is not confirmed'),
    'no yearly reconfirmation': (lambda d: api(d)['terms'].update(confirm_cadence='Periodic (Event-Driven)'), 'each year'),
    'an AISP table without its residency term': (text('aisp', '| Residency |', '| Region |'), 'must state Residency'),
    'an unapproved catalog model': (lambda d: api(d)['catalog_ids'].append('open-weight-llm'), 'not an approved catalog model'),
    'key access enabled': (lambda d: api(d)['credentials'].update(local_auth='enabled'), 'key access must be disabled'),
    'a register that no longer denies the key': (lambda d: next(c for c in d['npe']['static_credentials'] if c['credential'] == api(d)['credentials']['npe_entry']).update(status='vaulted'), 'must deny the key'),
    'a missing policy definition': (lambda d: d['policies'].discard('kestrel-ai-local-auth-disabled.json'), 'no Azure Policy definition'),
    'a plan rule that allows keys': (text('rego', 'local_auth_enabled != false', 'local_auth_enabled == null'), 'plan rule must deny'),
    'a vaulted model API key': (lambda d: d['secrets']['secrets'].append({'name': 'aoai-api-key', 'vault': 'ml-prod'}), 'looks like a model API key'),
}

failed = []
found = cv.check(REAL)
print(f"{'passed' if not found else 'FAILED'}: the real register {found if found else ''}")
failed += ['the real register'] if found else []
for label, (change, expect) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = cv.check(d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
