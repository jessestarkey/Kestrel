"""Prove check_program.py passes the real privacy program record and rejects each broken copy.

Each case changes one thing in a deep copy of the record or its sources, and must fail for
its own reason. Entries are found by ID, never by a placeholder value, and dates are built
from tools/clock.json.
Run from the repository root: python tools/privacy/test_check_program.py
"""
import copy, datetime, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_program as cp  # noqa: E402

REC = yaml.safe_load(open(os.path.join(HERE, 'program.yaml'), encoding='utf-8'))
SRC = cp.load_sources()
CLOCK = SRC['clock']


def ago(days):
    return CLOCK - datetime.timedelta(days=days)


def sys_(d, sid):
    return next(s for s in d['rec']['inventory'] if s['id'] == sid)


def req(d, rid):
    return next(e for e in d['rec']['requests']['log'] if e['id'] == rid)


def letter(d):
    return next(l for l in d['src']['letters'] if l['id'] == 'APPT-2028-001')


CASES = {
    'a charter with no approval': (lambda d: d['rec']['charter'].pop('decision'), '(1) the charter names no approval'),
    'a tier the CCSD does not set': (lambda d: d['rec']['charter'].update(overlay_tier='Moderate'), '(1) the Privacy Overlay tier'),
    'no First Amendment bar': (lambda d: d['rec']['charter'].update(first_amendment_bar=False), 'First Amendment'),
    'an official with no letter': (lambda d: d['rec']['official'].update(letter='APPT-2099-001'), "(2) the privacy officer's letter"),
    'a letter signed by the ISSM': (lambda d: letter(d).update(signed_by='ISSM'), "(2) the privacy officer's letter"),
    'a letter for someone else': (lambda d: letter(d).update(holder='Victor Alvarado'), "(2) the privacy officer's letter"),
    'an official with no stated time': (lambda d: d['rec']['official'].pop('time'), 'no stated time'),
    'a collection with no system of record': (lambda d: sys_(d, 'splunk').update(record_of=[]), '(3) telemetry has 0 systems of record'),
    'a collection with two systems of record': (lambda d: sys_(d, 'entra-id').update(record_of=['accounts']), '(3) accounts has 2 systems of record'),
    'a collection the PIA does not assess': (lambda d: sys_(d, 'service-desk')['collections'].append('health-records'), 'which the PIA does not assess'),
    'a record held nowhere it is the record of': (lambda d: sys_(d, 'cyberark').update(record_of=['service-desk']), 'but does not hold it'),
    'a steward the charter does not name': (lambda d: sys_(d, 'raw-collection').update(steward='ML Team lead'), "steward for imagery is not the one the charter names"),
    'records sent to an unnamed party': (lambda d: sys_(d, 'raw-collection')['recipients'].append('partner'), 'neither an inventory system nor a party'),
    'no privacy curriculum owner': (lambda d: next(c for c in d['src']['training']['curricula'] if c['id'] == 'privacy-handling').update(owner='Data Team'), '(4) the role-based privacy curriculum'),
    'a request type with no systems notified': (lambda d: d['rec']['requests']['fields'].remove('Systems notified'), '(5) the request type'),
    'a request type acknowledging too late': (lambda d: d['rec']['requests'].update(acknowledge_working_days=30), '(5) the request type'),
    'a request with an unknown kind': (lambda d: req(d, 'PRR-2028-001').update(kind='deletion'), '(5) PRR-2028-001 names an unknown kind'),
    'a request on the wrong system of record': (lambda d: req(d, 'PRR-2028-001').update(system_of_record='entra-id'), '(5) PRR-2028-001 names an unknown kind'),
    'a request acknowledged late': (lambda d: req(d, 'PRR-2028-001').update(received=ago(40), acknowledged=ago(10)), 'was not acknowledged within'),
    'a request closed before it arrived': (lambda d: req(d, 'PRR-2028-001').update(received=ago(5), acknowledged=ago(5), closed=ago(10)), 'closed before it was received'),
    'a correction that skipped a system': (lambda d: req(d, 'PRR-2028-001')['propagated_to'].remove('cyberark'), "never reached ['cyberark']"),
    'a redirection with no reason': (lambda d: req(d, 'PRR-2028-002').pop('reason'), 'gives no reason'),
    'a dispute decided by the steward': (lambda d: req(d, 'PRR-2028-002').update(disposition='disputed', adjudicated_by='IT Operations lead'), 'not adjudicated by the privacy officer'),
    'a program not reviewed within the year': (lambda d: (d['rec']['charter'].update(approved=ago(800)), [x.update(date=ago(400)) for x in d['rec']['reviews']['log']]),
                                               '(6) the program has not been reviewed'),
    'a review that skipped the inventory': (lambda d: d['rec']['reviews']['log'].append({'date': ago(5), 'covered': ['The charter']}), 'skipped part of the program'),
}

failed = []
found = cp.check(REC, SRC)
if found:
    failed.append(f'the real record should pass, but: {found}')
for name, (mutate, expect) in CASES.items():
    d = {'rec': copy.deepcopy(REC), 'src': copy.deepcopy(SRC)}
    mutate(d)
    errs = cp.check(d['rec'], d['src'])
    if not any(expect in e for e in errs):
        failed.append(f'{name}: expected {expect!r}, got {errs}')
if failed:
    sys.exit('test_check_program failed:\n  ' + '\n  '.join(failed))
print(f'test_check_program: the real record passes, and all {len(CASES)} broken copies fail for their own reason')
