"""Test the VPMP tier decisions. Run: python infra/vpmp/test_tier.py"""
import datetime as dt
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tier import decide, due, inputs, load, ssvc, vulnrichment_path

T = load()
D = dt.date
VULNRICHMENT = {'containers': {'adp': [
    {'providerMetadata': {'shortName': 'other'}, 'metrics': []},
    {'providerMetadata': {'shortName': 'CISA-ADP'}, 'metrics': [
        {'other': {'type': 'kev', 'content': {'dateAdded': '2024-04-12'}}},
        {'other': {'type': 'ssvc', 'content': {'options': [{'Exploitation': 'active'}, {'Automatable': 'yes'}, {'Technical Impact': 'total'}]}}},
    ]},
]}}
CASES = [
    ('a known exploited flaw with total control needs triage', decide(T, False, True, False, True), '3-day-triage'),
    ('CISA marking triage overrides partial control', decide(T, False, True, False, False, cisa_triage=True), '3-day-triage'),
    ('an exposed, automatable, total flaw outside KEV takes 3 days', decide(T, True, False, True, True), '3-day'),
    ('a known exploited partial flaw takes 14 days', decide(T, True, True, True, False), '14-day'),
    ('an internal flaw meeting nothing waits for the next upgrade', decide(T, False, False, False, False), 'next-upgrade'),
    ('a mission-critical asset moves up one tier', decide(T, False, False, False, False, move_up=True), '60-day'),
    ('moving up never reaches triage', decide(T, True, False, True, True, move_up=True), '3-day'),
    ('moving up leaves triage alone', decide(T, True, True, True, True, move_up=True), '3-day-triage'),
    ('the Vulnrichment path buckets by thousand', vulnrichment_path('CVE-2024-3400'), '2024/3xxx/CVE-2024-3400.json'),
    ('a five-digit number keeps its bucket', vulnrichment_path('CVE-2024-25522'), '2024/25xxx/CVE-2024-25522.json'),
    ('the SSVC block is read from CISA-ADP', ssvc(VULNRICHMENT), (True, True)),
    ('a record without SSVC is unrated', ssvc({'containers': {'cna': {}}}), None),
    ('an unrated flaw counts as automatable and total', (lambda x: (x['automatable'], x['total']))(inputs(T, set(), None)), (True, True)),
    ('a ticket without an exposure label counts as exposed', inputs(T, {'cvss-high'}, (False, False))['exposed'], True),
    ('an internal label is respected', inputs(T, {'exposure-internal'}, (False, False))['exposed'], False),
    ('an agent-callable app moves up', inputs(T, {'exposure-internal', 'agent-callable'}, (False, False))['move_up'], True),
    ('the clock starts at discovery', due(T, '14-day', D(2028, 1, 10)), D(2028, 1, 24)),
    ('an earlier KEV listing starts the clock', due(T, '3-day-triage', D(2028, 1, 10), D(2028, 1, 2)), D(2028, 1, 5)),
]
failed = [(n, got, want) for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'pass' if got == want else 'FAIL'}: {n}" + ('' if got == want else f' (got {got!r}, want {want!r})'))
if failed:
    sys.exit(f'{len(failed)} tier cases failed')
print(f'{len(CASES)} tier cases pass')
