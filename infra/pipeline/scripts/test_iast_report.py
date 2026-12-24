"""Prove iast_report.py writes SARIF the findings run reads as Contrast findings. AP-3.2.2.

Run from the repository root: python infra/pipeline/scripts/test_iast_report.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'findings'))
import iast_report  # noqa: E402
import aggregate  # noqa: E402

TRACES = [
    {'uuid': 'T1', 'rule_name': 'sql-injection', 'cwe': 89, 'severity': 'CRITICAL', 'title': 'SQL injection from "q" parameter',
     'request': 'GET /products/search', 'events': [{'type': 'source', 'file': 'app/main.py', 'line': 41},
                                                   {'type': 'trigger', 'file': 'app/db.py', 'line': 77}]},
    {'uuid': 'T2', 'rule_name': 'reflected-xss', 'severity': 'MEDIUM', 'title': 'Reflected XSS', 'events': []},
]
failures = []


def expect(what, ok):
    if not ok:
        failures.append(what)


doc = iast_report.sarif('analyst-portal', TRACES)
run = doc['runs'][0]
expect('the tool is Contrast', run['tool']['driver']['name'] == 'Contrast')
r1 = run['results'][0]
expect('a finding is located at the vulnerable call, the last event', r1['locations'][0]['physicalLocation']['artifactLocation']['uri'] == 'app/db.py')
expect('the data flow from source to sink is kept', len(r1['codeFlows'][0]['threadFlows'][0]['locations']) == 2)
expect('the route the request reached is in the message', 'GET /products/search' in r1['message']['text'])
expect('a finding with no events still has a location', run['results'][1]['locations'][0]['physicalLocation']['artifactLocation']['uri'] == 'unknown')
recs = aggregate.sarif(doc, 'kestrel/mt1/analyst-portal')
expect('the findings run reads the CWE and the Contrast source', recs[0]['weakness'] == 'CWE-89' and recs[0]['sources'] == ['contrast'] and recs[0]['severity'] == 'High')
expect('a Contrast finding counts as externally reachable', 'contrast' in aggregate.REACHABLE)
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print('iast_report.py writes SARIF with the route, location, and data flow, which the findings run reads as Contrast findings')
