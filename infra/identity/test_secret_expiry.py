"""Tests the expiry job's findings on made-up vault listings, with no vault reached.

Run from the repository root: python infra/identity/test_secret_expiry.py
"""
import os
import sys
from datetime import datetime, timedelta, timezone

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import secret_expiry as e  # noqa: E402

reg = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'secrets.yaml'), encoding='utf-8'))
now = datetime(2028, 2, 1, 6, 0, tzinfo=timezone.utc)
day = timedelta(days=1)
healthy = {}
for s in reg['secrets']:
    healthy.setdefault(s['vault'], {})[s['name']] = now + (20 if s['rotation'] == 'rotator' else 60) * day


def run(vault, name, exp=..., extra=None):
    listed = {v: dict(m) for v, m in healthy.items()}
    if exp is ...:
        del listed[vault][name]
    else:
        listed[vault][name] = exp
    if extra:
        listed[vault][extra] = now + 10 * day
    got = {(f['vault'], f['secret']): f['status'] for f in e.findings(reg, listed, now)}
    return got[(vault, extra or name)]


def canary_findings():
    """DE-1.5.1. The findings that name a canary the deception register lists, which must be none."""
    vault, name = sorted(e.canaries())[0]
    listed = {v: dict(m) for v, m in healthy.items()}
    listed.setdefault(vault, {})[name] = now + 300 * day
    return [f for f in e.findings(reg, listed, now, e.canaries()) if (f['vault'], f['secret']) == (vault, name)]


cases = [
    ('a healthy estate reports nothing', all(f['status'] == 'ok' for f in e.findings(reg, healthy, now)), True),
    ('an expired token', run('plat-prod', 'dtrack-jira-token', now - day), 'expired'),
    ('a secret with no expiry', run('plat-prod', 'confluence-license', None), 'no-expiry'),
    ('a token set to outlive its cadence', run('plat-prod', 'dtrack-jira-token', now + 200 * day), 'too-long'),
    ('a token within 30 days', run('plat-prod', 'dtrack-jira-token', now + 20 * day), 'due'),
    ('a rotator credential the rotator missed', run('plat-prod', 'dtrack-db-password', now + 3 * day), 'rotation-failed'),
    ('a rotator credential inside its normal window', run('plat-prod', 'dtrack-db-password', now + 6 * day), 'ok'),
    ('a secret removed from the vault', run('dmz', 'edge-tls'), 'missing'),
    ('a secret nobody registered', run('plat-prod', 'dtrack-jira-token', now + 60 * day, extra='old-admin-password'), 'unregistered'),
    ('a canary vault secret is skipped', canary_findings(), []),
]
bad = [n for n, got, want in cases if got != want]
for n, got, want in cases:
    print(f"{'ok' if got == want else 'FAILED (' + str(got) + ')'}: {n}")
if bad:
    sys.exit(f'{len(bad)} expiry cases failed')
print(f'{len(cases)} expiry cases pass')
