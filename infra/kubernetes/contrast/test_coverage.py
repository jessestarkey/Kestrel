"""Prove coverage.py reports every production instance running without its agent. AP-5.9.1.

Run from the repository root: python infra/kubernetes/contrast/test_coverage.py
"""
import datetime as dt, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import coverage  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'contrast.yaml'), encoding='utf-8'))
NOW = dt.datetime(2099, 1, 1, 6, 0, tzinfo=dt.timezone.utc)
MARK = REG['coverage']['injection_annotation']


def pod(name, ns, injected=True, phase='Running'):
    ann = {MARK: 'true'} if injected else {}
    return {'metadata': {'name': name, 'namespace': ns, 'annotations': ann}, 'status': {'phase': phase}}


SERVERS = [{'name': 'kubernetes-analyst-portal', 'last_activity': '2099-01-01T05:50:00Z'},
           {'name': 'kubernetes-llm-assistant', 'last_activity': '2098-12-31T05:00:00Z'}]
failures = []


def expect(what, ok):
    if not ok:
        failures.append(what)


g = coverage.gaps(REG, [pod('portal-1', 'analyst-portal')], 'mt1-prod', SERVERS, NOW)
expect('an injected pod whose agent reported recently is covered', g == [])
g = coverage.gaps(REG, [pod('portal-2', 'analyst-portal', injected=False)], 'mt1-prod', SERVERS, NOW)
expect('a pod the operator did not inject is a gap', len(g) == 1 and 'did not inject' in g[0]['reasons'][0])
g = coverage.gaps(REG, [pod('assistant-1', 'llm-assistant')], 'mt1-prod', SERVERS, NOW)
expect('a namespace whose agent went silent is a gap', len(g) == 1 and 'window' in g[0]['reasons'][0])
g = coverage.gaps(REG, [pod('report-1', 'report-index', injected=False)], 'mt1-prod', SERVERS, NOW)
expect('a namespace with no production agent is not judged here', g == [])
g = coverage.gaps(REG, [pod('portal-3', 'analyst-portal', injected=False, phase='Succeeded')], 'mt1-prod', SERVERS, NOW)
expect('a pod that is not running is not judged', g == [])
g = coverage.gaps(REG, [pod('workbench-1', 'signals-workbench')], 'mt2-prod', SERVERS, NOW)
expect('a namespace the TeamServer never heard from is a gap', len(g) == 1 and g[0]['application'] == 'workbench')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print('coverage.py passes covered instances and reports each uninjected, silent, or unheard instance')
