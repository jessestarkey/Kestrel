"""Confirm an authenticated DAST scan stayed signed in. AP-3.2.3, under ASP Section 5.

A scanner that loses its session keeps crawling and reporting, but only over what an
anonymous client can reach, so its clean report proves nothing about the authenticated
application. This script reads the scan's report and fails when either holds:
  (1) the scanned resources do not include the profile's canary, a path only the
      profile's role can reach, so the scan never reached the authenticated views
  (2) the scanned resources include one of the application's sign-in paths from
      infra/network/waf.yaml, which a lapsed token is redirected to

The scanned resources are the report's scan.scanned_resources list, which GitLab's DAST
report format records for each request the scan made.

Usage: python3.12 dast_coverage.py REPORT APPLICATION CANARY [--waf FILE]
"""
import argparse, json, os, sys
from urllib.parse import urlparse

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
WAF = os.path.join(HERE, '..', '..', 'network', 'waf.yaml')


def problems(report, sign_in_paths, canary):
    paths = [urlparse(r.get('url', '')).path or '/' for r in (report.get('scan') or {}).get('scanned_resources') or []]
    out = []
    if not paths:
        out.append('the report lists no scanned resources, so coverage cannot be shown')
        return out
    if not any(p == canary or p.startswith(canary.rstrip('/') + '/') for p in paths):
        out.append(f'the scan never reached {canary}, so it did not test the authenticated views')
    hit = sorted({p for p in paths for s in sign_in_paths if p.startswith(s)})
    if hit:
        out.append(f"the scan reached sign-in paths {', '.join(hit)}, so its session lapsed during the scan")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('report')
    ap.add_argument('application')
    ap.add_argument('canary')
    ap.add_argument('--waf', default=WAF)
    a = ap.parse_args(argv)
    apps = yaml.safe_load(open(a.waf, encoding='utf-8'))['applications']
    if a.application not in apps:
        print(f'{a.application} is not an edge application in waf.yaml')
        return 1
    found = problems(json.load(open(a.report, encoding='utf-8')), apps[a.application].get('sign_in_paths') or [], a.canary)
    for p in found:
        print(f'FAIL    {p}')
    if found:
        print('Fix the scan identity or the profile, and rerun the scan. Its findings do not cover the authenticated application.')
        return 1
    print(f'{a.application}: the scan reached {a.canary} and no sign-in path, so it stayed signed in')
    return 0


if __name__ == '__main__':
    sys.exit(main())
