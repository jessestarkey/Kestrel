"""Check a deployed decision service before its policy bundle is promoted. DA-1.2.2.

The policy pipeline deploys each new bundle to the dev/test replicas first, then runs
this script against each of them. It sends every probe in infra/policy/abac/probes to the
service and compares the answer with the probe's expected one. The probes' answers are
proved against the policy itself by probes_test.rego, so a mismatch here means the
deployed service is not running the policy the repository holds. Any mismatch, or a probe
with no answer, stops the promotion.

Run: python infra/access/promote.py https://pdp.example:8181
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from pep import _ask, PATH


def check(base, probes=None, timeout=2.0):
    probes = probes or json.load(open(os.path.join(ROOT, 'infra', 'policy', 'abac', 'probes', 'data.json'), encoding='utf-8'))
    wrong = []
    for p in probes:
        try:
            got = (_ask(base.rstrip('/') + PATH, p['input'], timeout).get('result') or {}).get('allow')
        except (OSError, ValueError) as e:
            got = f'no answer ({e})'
        if got is not p['allow']:
            wrong.append(f"{p['id']}: expected {p['allow']}, the service answered {got}")
    return wrong


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    wrong = check(sys.argv[1])
    if wrong:
        sys.exit('do not promote this bundle:\n' + '\n'.join(wrong))
    print('every probe answered as the policy does, so the bundle may be promoted')
