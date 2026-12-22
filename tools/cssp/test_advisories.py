"""Prove advisories.py lands each CSSP advisory where IRP Section 8 says it goes.

The bundle is a notional STIX 2.1 bundle built here, with documentation addresses only.
Run from the repository root: python tools/cssp/test_advisories.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from advisories import route  # noqa: E402

IND = {'type': 'indicator', 'id': 'indicator--1', 'pattern': "[ipv4-addr:value = '203.0.113.7']"}
VUL = {'type': 'vulnerability', 'id': 'vulnerability--1', 'name': 'CVE-2028-10001'}
TTP = {'type': 'attack-pattern', 'id': 'attack-pattern--1',
       'external_references': [{'source_name': 'mitre-attack', 'external_id': 'T1078'}]}


def report(rid, refs, **drop):
    r = {'type': 'report', 'id': rid, 'name': f'Advisory {rid}', 'published': '2028-09-01T00:00:00Z', 'object_refs': refs}
    for k in drop:
        r.pop(k)
    return r


INCIDENTS = [
    {'key': 'INC-2099-0101', 'indicators': ['203.0.113.7'], 'cves': [], 'techniques': []},
    {'key': 'INC-2099-0102', 'indicators': [], 'cves': ['CVE-2028-10001'], 'techniques': ['T1078']},
    {'key': 'INC-2099-0103', 'indicators': ['198.51.100.9'], 'cves': [], 'techniques': []},
]
bundle = {'type': 'bundle', 'objects': [IND, VUL, TTP,
                                        report('report--a', ['indicator--1']),
                                        report('report--b', ['vulnerability--1', 'attack-pattern--1']),
                                        report('report--c', ['indicator--404']),
                                        report('report--d', ['indicator--1'], published=True)]}
got = {r['advisory']: r for r in route(bundle, INCIDENTS)}
checks = {
    'an indicator match lands on its incident only': [h['incident'] for h in got['report--a'].get('comment_on', [])] == ['INC-2099-0101'],
    'a CVE and technique match name both reasons': got['report--b'].get('comment_on') == [{'incident': 'INC-2099-0102', 'matched_on': ['cves', 'techniques']}],
    'an advisory matching nothing goes to the queue': got['report--c'].get('queue') and 'no open incident' in got['report--c']['reason'],
    'a malformed report goes to the queue with its reason': got['report--d'].get('queue') and 'published' in got['report--d']['reason'],
    'no advisory is dropped': set(got) == {'report--a', 'report--b', 'report--c', 'report--d'},
}
failed = [k for k, ok in checks.items() if not ok]
for k, ok in checks.items():
    print(f"{'ok' if ok else 'FAILED'}: {k}")
if failed:
    sys.exit(f'{len(failed)} routing cases failed')
print(f'{len(checks)} routing cases hold')
