"""Prove check_criticality_feed.py rejects a broken chain from rating to severity. RS-2.4.2.

The committed sources pass. Each case breaks one link in a copy held in memory, and the
check must report it.
Run from the repository root: python infra/response/test_check_criticality_feed.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_criticality_feed as C  # noqa: E402

base = C.sources()
failed = []


def case(name, change, rule):
    s = copy.deepcopy(base)
    change(s)
    errs = C.check(s)
    ok = any(e.startswith(rule) for e in errs)
    print(f"{'rejected' if ok else 'MISSED'}: {name}")
    if not ok:
        failed.append(name)


if C.check(base):
    sys.exit(f'the committed sources fail: {C.check(base)}')
print('held: the committed sources pass')


def drop_floor(s):
    del s['model']['inputs']['event']['compromise']['mission-support']


def swap_priority(s):
    s['priority']['mission-critical'], s['priority']['administrative'] = s['priority']['administrative'], s['priority']['mission-critical']


def flat(s):
    for k in s['model']['inputs']['event']['compromise']:
        s['model']['inputs']['event']['compromise'][k] = 2


def bad_rating(s):
    s['register']['systems'][0]['rating'] = 'critical'


def lowest_default(s):
    s['unrated'] = 'administrative'


def enrichment_disagrees(s):
    s['automation']['incidents']['enrichment']['mission_criticality']['on_missing'] = 'Treated as administrative'


def not_from_assets(s):
    s['automation']['incidents']['enrichment']['mission_criticality']['source'] = 'The analyst'


def irp_silent(s):
    s['irp'] = s['irp'].replace('An asset with no rating is treated as', 'An asset with no rating is scored as')


case('a level with no severity floor', drop_floor, '(1)')
case('a register rating outside the scheme', bad_rating, '(1)')
case('a less critical level with a higher priority', swap_priority, '(2)')
case('every level scoring the same floor', flat, '(2)')
case('an unrated asset defaulting to the lowest level', lowest_default, '(3)')
case('the enrichment naming a different default', enrichment_disagrees, '(3)')
case('the rating not read from Assets', not_from_assets, '(4)')
case('an IRP that drops the unrated default', irp_silent, '(5)')

if failed:
    sys.exit(f'{len(failed)} broken copies passed: {failed}')
print('the committed feed held and 8 broken copies were rejected')
