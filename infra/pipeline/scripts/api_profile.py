"""Write one API's fuzzing variables from infra/pipeline/api-tests.yaml. AP-3.4.1.

The api-prepare job runs this, and the fuzzing job reads the result as a dotenv report:

  FUZZAPI_TARGET_URL     the service's own stage address, not the edge
  FUZZAPI_PROFILE        the profile api-tests.yaml names for the API
  FUZZAPI_EXCLUDE_PATHS  the inventory's retired versions, which api_tests.py probes instead
  SCAN_CLIENT_ID         the allowed scan identity, whose token the job exchanges
  SCAN_AUDIENCE          the API's stage audience

An API that waits on a task is refused, so it never runs half configured.

Usage: python3.12 api_profile.py API
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))


def variables(api, inventory, cfg):
    entry = next((e for e in inventory['apis'] if e['id'] == api), None)
    t = next((e for e in cfg['apis'] if e['api'] == api), None)
    if entry is None or t is None:
        raise ValueError(f'{api} needs an entry in both the runtime API inventory and api-tests.yaml')
    if t.get('pending'):
        raise ValueError(f"{api} waits on {t['pending']}")
    allowed = next((v for v in t['identities'].values() if v.get('allowed') and v.get('client_id')), None)
    if allowed is None:
        raise ValueError(f'{api} has no allowed scan identity to fuzz as')
    out = {'FUZZAPI_TARGET_URL': t['target'], 'FUZZAPI_PROFILE': t['fuzzing_profile'],
           'SCAN_CLIENT_ID': allowed['client_id'], 'SCAN_AUDIENCE': t['audience']}
    if entry.get('retired'):
        out['FUZZAPI_EXCLUDE_PATHS'] = ';'.join(f'{r.rstrip("/")}/*' for r in entry['retired'])
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: api_profile.py API')
    inv = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'apis.yaml'), encoding='utf-8'))
    cfg = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'api-tests.yaml'), encoding='utf-8'))
    try:
        v = variables(sys.argv[1], inv, cfg)
    except ValueError as e:
        sys.exit(str(e))
    sys.stdout.write(''.join(f'{k}={x}\n' for k, x in v.items()))
