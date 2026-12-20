"""Prove the attribute sync withdraws what its sources withdraw. DA-1.2.5.

Run from the repository root: python infra/access/test_attribute_sync.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attribute_sync import decide

BOTH = ['Payload Vendor A', 'Payload Vendor B']
staff = [{'dod_id': str(1000000000 + i), 'eligibility': 'eligible', 'vendor_rights': ['Payload Vendor A']} for i in range(60)]
first = staff[0]['dod_id']
failed = []


def check(name, cond):
    print(f"{'ok' if cond else 'WRONG'}: {name}")
    if not cond:
        failed.append(name)


ups, _ = decide(staff, [{'dod_id': first, 'kind': 'suspend', 'at': '2099-01-01T00:00'}])
check('a suspension sets the attribute to suspended within 4 hours',
      ups == [{'dod_id': first, 'attribute': 'eligibility', 'value': 'suspended', 'why': "the PSO's suspend event", 'within_hours': 4}])

ups, _ = decide(staff, [{'dod_id': first, 'kind': 'debrief', 'at': '2099-01-01T00:00'}])
check('a debriefing withdraws eligibility and every vendor right',
      {(u['attribute'], str(u['value'])) for u in ups} == {('eligibility', 'withdrawn'), ('vendor_rights', '[]')})

two = [dict(staff[0], vendor_rights=BOTH)]
ups, _ = decide(two, [{'dod_id': first, 'kind': 'agreement-end', 'vendor': 'Payload Vendor B', 'at': '2099-01-01T00:00'}])
check("an agreement's end removes only that vendor", ups and ups[0]['value'] == ['Payload Vendor A'])

ups, _ = decide(staff, [{'dod_id': first, 'kind': 'suspend', 'at': '2099-01-01T00:00'},
                        {'dod_id': first, 'kind': 'restore', 'at': '2099-01-02T00:00'}])
check('events apply in time order, so a later restoration stands', ups[-1]['value'] == 'eligible')

extract = [{'dod_id': p['dod_id'], 'eligibility': 'eligible'} for p in staff[1:]]
ups, halted = decide(staff, [], extract)
check("a person absent from the PSO's extract is withdrawn", not halted and ups[0]['dod_id'] == first and ups[0]['value'] == 'withdrawn')

ups, halted = decide(staff, [], extract[:30])
check('a truncated extract halts instead of withdrawing half the staff', halted and not ups)

ups, halted = decide(staff, [], [{'dod_id': p['dod_id'], 'eligibility': 'eligible'} for p in staff])
check('an extract that matches the directory changes nothing', not halted and ups == [])

try:
    decide(staff, [{'dod_id': first, 'kind': 'promote'}])
    check('an unknown event kind is refused', False)
except ValueError:
    check('an unknown event kind is refused', True)

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('the attribute sync withdraws what each source withdraws, and halts on a truncated extract')
