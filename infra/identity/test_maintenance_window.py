"""Prove maintenance_window.py opens, closes, extends, and reviews a window by its rules.

Times are built from the zone model's schedule on a Tuesday far from the demo clock, so a
change to the window moves the cases with it.
Run from the repository root: python infra/identity/test_maintenance_window.py
"""
import copy, datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import maintenance_window as mw

TUESDAY = dt.date(2099, 3, 10)
assert TUESDAY.weekday() == 1
(start, end), = mw.spans(mw.REG['schedule']['firewall_schedule'], TUESDAY)
(ext_start, ext_end), = mw.spans(mw.REG['extension']['schedule'], TUESDAY)
at = lambda t, m=0: (t + dt.timedelta(minutes=m)).isoformat()
F = mw.REG['request']['jira_fields']


def jira(key, maintainer, approver, tools, status='Approved', vendor=None, inspected=None):
    """A request as Jira's REST API returns it."""
    return {'key': key, 'fields': {'status': {'name': status}, F['window']: TUESDAY.isoformat(), F['site']: {'value': 'os1'},
            F['change']: 'CHG-2099-0001', F['maintainer']: {'name': maintainer}, F['approver']: {'name': approver},
            F['devices']: [{'value': 'os1-gcs-01'}], F['tools']: [{'value': t} for t in tools],
            F['inspections']: [{'value': t} for t in (tools if inspected is None else inspected)], F['vendor_case']: vendor}}


OPEN = {'now': at(start, 5), 'site': 'os1', 'change': {'id': 'CHG-2099-0001', 'status': 'Approved', 'airborne_check': 'True'},
        'requests': [jira('FMA-2099-0001', 'ana', 'lead', ['site-maintenance-console'])], 'vendor_requests': []}


def opened(**change):
    d = copy.deepcopy(OPEN)
    for k, v in change.items():
        d[k] = v
    return mw.open_window(d)


failed = []


def expect(name, ok):
    if not ok:
        failed.append(name)
    print(f"{'ok' if ok else 'WRONG'}: {name}")


expect('an approved maintainer joins inside the window', opened() == {'open': True, 'reasons': [], 'add': ['ana'], 'refused': []})
expect('no window outside the schedule', not opened(now=at(end, 30))['open'])
expect('no window on an unapproved change', not opened(change={**OPEN['change'], 'status': 'Waiting for approval'})['open'])
expect('no window without the airborne check', not opened(change={**OPEN['change'], 'airborne_check': 'False'})['open'])
expect('a self-approved request is refused', opened(requests=[jira('FMA-2099-0002', 'ana', 'ana', [])])['add'] == [])
expect('a pending request is refused', opened(requests=[jira('FMA-2099-0003', 'ana', 'lead', [], status='Waiting for approval')])['add'] == [])
expect('an uninspected tool keeps its maintainer out', opened(requests=[jira('FMA-2099-0004', 'ana', 'lead', ['site-maintenance-console'], inspected=[])])['add'] == [])
expect('a vendor needs a vendor support request', opened(requests=[jira('FMA-2099-0005', 'vic', 'lead', [], vendor='VSA-2099-0001')])['add'] == [])
expect('a vendor with an open request joins', opened(requests=[jira('FMA-2099-0005', 'vic', 'lead', [], vendor='VSA-2099-0001')],
                                                     vendor_requests=[{'engineer': 'vic', 'status': 'open'}])['add'] == ['vic'])
expect('a request for another site is refused', mw.open_window({**OPEN, 'site': 'os2'})['add'] == [])

expect('the close empties the group', mw.close_window({'now': at(end), 'members': ['ana']}) == {'remove': ['ana'], 'end_sessions': True})
expect('the sweep keeps members inside the window', mw.close_window({'now': at(start, 60), 'sweep': 'true', 'members': ['ana']})['remove'] == [])
expect('the sweep removes members outside the window', mw.close_window({'now': at(start, -60), 'sweep': 'true', 'members': ['ana']})['remove'] == ['ana'])
expect('a granted extension keeps members after the window', mw.close_window({'now': at(ext_start, 30), 'overrun': {'granted': 'True'}, 'members': ['ana']})['remove'] == [])
expect('an extension ends at its schedule', mw.close_window({'now': at(ext_end), 'overrun': {'granted': True}, 'members': ['ana']})['remove'] == ['ana'])

EXT = {'site': 'os1', 'requested': at(end, -20), 'window_end': at(end), 'earlier_extensions': 0,
       'overrun': {'minutes': 60, 'approvals': [{'role': r, 'by': f'p{i}'} for i, r in enumerate(mw.REG['extension']['approvers'])]}}
expect('an extension with both approvals is granted', mw.extend_window(EXT)['extended_sites'] == ['os1'])
one = copy.deepcopy(EXT)
one['overrun']['approvals'] = one['overrun']['approvals'][:1]
expect('one approval is not enough', not mw.extend_window(one)['granted'])
same = copy.deepcopy(EXT)
for a in same['overrun']['approvals']:
    a['by'] = 'p0'
expect('both approvals from one person are not enough', not mw.extend_window(same)['granted'])
expect('an extension past the schedule is refused', not mw.extend_window({**EXT, 'overrun': {**EXT['overrun'], 'minutes': mw.REG['extension']['max_minutes'] + 1}})['granted'])
expect('a second extension is refused', not mw.extend_window({**EXT, 'earlier_extensions': 1})['granted'])
expect('an extension asked after the window ends is refused', not mw.extend_window({**EXT, 'requested': at(end, 5)})['granted'])

REC = {'window': {'date': 'DATE-PENDING', 'start': '02:00', 'end': '06:00'},
       'requests': [{'maintainer': 'ana', 'devices': ['os1-gcs-01'], 'status': 'Approved'}],
       'sessions': [{'user': 'ana', 'device': 'os1-gcs-01', 'start': '02:10', 'end': '03:00'}],
       'retrieved': ['os1-gcs-01 local administrator'],
       'close': {'group_emptied': True, 'credentials_changed': ['os1-gcs-01 local administrator']}}
expect('a clean window has no deviations', mw.review(REC) == [])
for name, change in {
    'a session by someone with no request': lambda r: r['sessions'].append({'user': 'bo', 'device': 'os1-gcs-01', 'start': '02:10', 'end': '02:20'}),
    'a session on a device the request does not name': lambda r: r['sessions'][0].update(device='os1-lre-01'),
    'a session past the window': lambda r: r['sessions'][0].update(end='06:30'),
    'a group left full at the close': lambda r: r['close'].update(group_emptied=False),
    'a retrieved credential not changed': lambda r: r['close'].update(credentials_changed=[]),
}.items():
    r = copy.deepcopy(REC)
    change(r)
    expect(f'the review finds {name}', len(mw.review(r)) == 1)
r = copy.deepcopy(REC)
r['sessions'][0]['end'] = '06:30'
r['overrun'] = {'granted': True, 'minutes': 60}
expect('a session inside a granted extension is no deviation', mw.review(r) == [])

if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print('every phase of the window decided as the register sets it')
