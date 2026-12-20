"""Write one DAST scan's variables from infra/pipeline/dast.yaml. AP-3.2.1 and AP-3.2.3.

The dast-prepare job runs this before each scan job, and the scan job reads the result as
a dotenv report. The variables come from the target, its profile, and the depth:

  DAST_APPLICATION         the application, for the coverage job
  DAST_TARGET_URL          the target's stage URL
  DAST_FULL_SCAN           true for active checks, at the release and scheduled depths
  DAST_CRAWL_TIMEOUT       the depth's crawl bound
  DAST_CRAWL_MAX_ACTIONS   the depth's action bound
  DAST_SCOPE_EXCLUDE_URLS  the sign-out paths, so the scan keeps its session
  DAST_SCOPE_ALLOW_HOSTS   the target's host alone, so headers reach no other host
  DAST_CANARY              the authenticated profile's canary path, for dast_coverage.py

An authenticated profile also gets SCAN_CLIENT_ID and SCAN_AUDIENCE, which the job uses
to exchange its ID token. A pending profile is refused, so it never runs as if it were
unauthenticated.

Usage: python3.12 dast_profile.py APPLICATION PROFILE DEPTH [--register FILE]
Prints KEY=value lines.
"""
import argparse, os, sys
from urllib.parse import urlparse

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), 'dast.yaml')


def variables(reg, application, profile, depth):
    target = next((t for t in reg['targets'] if t['application'] == application), None)
    if target is None:
        raise ValueError(f'{application} has no DAST target in dast.yaml')
    if target.get('scanned_by'):
        raise ValueError(f"{application} is scanned by {target['scanned_by']}, not by DAST")
    if depth not in reg['depths']:
        raise ValueError(f'{depth} is not a depth in dast.yaml')
    p = next((p for p in target['profiles'] if p['id'] == profile), None)
    if p is None:
        raise ValueError(f'{application} has no profile {profile}')
    if p.get('pending'):
        raise ValueError(f"{application} {profile} waits on {p['pending']}")
    d = reg['depths'][depth]
    out = {
        'DAST_APPLICATION': application,
        'DAST_TARGET_URL': target['url'],
        'DAST_FULL_SCAN': 'true' if d['full_scan'] else 'false',
        'DAST_CRAWL_TIMEOUT': d['crawl_timeout'],
        'DAST_CRAWL_MAX_ACTIONS': str(d['crawl_max_actions']),
        'DAST_SCOPE_EXCLUDE_URLS': ','.join(target['url'] + x for x in reg['exclude_paths']),
        'DAST_SCOPE_ALLOW_HOSTS': urlparse(target['url']).hostname,
    }
    if profile != 'unauthenticated':
        out.update({'DAST_CANARY': p['canary'], 'SCAN_CLIENT_ID': p['client_id'], 'SCAN_AUDIENCE': target['audience']})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('application')
    ap.add_argument('profile')
    ap.add_argument('depth')
    ap.add_argument('--register', default=REGISTER)
    a = ap.parse_args(argv)
    try:
        v = variables(yaml.safe_load(open(a.register, encoding='utf-8')), a.application, a.profile, a.depth)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    sys.stdout.write(''.join(f'{k}={x}\n' for k, x in v.items()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
