"""Check the non-compliant cryptographic usage findings. DA-3.1.3, under KMP Section 1.

The rules:
  (1) Every finding has a unique ID, a target, a rule noncompliance.py raises, the
      cryptographic inventory entry it concerns, a severity, the date it was found, and a
      disposition of remediate or mitigation.
  (2) A remediation names its owner and action, and is due no later than its severity
      allows, unless an open POA&M item carries it past that limit. An open remediation
      past its due date on the clock fails.
  (3) A mitigation names a mitigation in the inventory for the same entry, so the use
      joins the inventory's reviewed exception population.
  (4) Every inventory entry whose module is unidentified has an open module finding, and
      an open module finding's entry is still unidentified.
  (5) A closed finding says when and how. Every source says what it covers and when it
      runs, and KMP Section 1 names this register.

Run from the repository root: python infra/crypto/check_noncompliance.py [repository-root]
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))
RULES = {'tls-version', 'tls-suite', 'tls-group', 'ssh-kex', 'ssh-cipher', 'ssh-mac', 'cert-key', 'cert-hash',
         'key-strength', 'key-hash', 'module-unlisted'}


def load(*parts):
    return yaml.safe_load(open(os.path.join(ROOT, *parts), encoding='utf-8'))


reg = load('infra', 'crypto', 'noncompliance.yaml')
inv = load('infra', 'crypto', 'inventory.yaml')
kmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
entries = {e['id']: e for e in inv['entries']}
mitigations = {m['id']: m for m in inv.get('mitigations') or []}
due_days = reg.get('due_days') or {}
# A remediation that misses its severity's limit goes on the POA&M, which then owns its date.
poam_items = load('tools', 'poam', 'poam.yaml')['items']
poam = {i['id'] for i in poam_items if i.get('status') != 'Completed'}
# A closed finding stays covered by the item that owned its date, even once that item completes.
poam_any = {i['id'] for i in poam_items}
errors = []


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


findings = reg.get('findings') or []
ids = [f.get('id') for f in findings]
for f in findings:
    where = f.get('id') or '(no id)'
    if ids.count(f.get('id')) != 1:
        errors.append(f'{where}: needs a unique ID')
    # (1)
    if not f.get('target') or f.get('rule') not in RULES or f.get('inventory') not in entries \
            or f.get('severity') not in due_days or not f.get('found'):
        errors.append(f'{where}: names its target, a known rule, an inventory entry, a severity, and when it was found')
        continue
    closed = f.get('status') == 'closed'
    # (5)
    if closed and (not f.get('closed') or not f.get('how')):
        errors.append(f'{where}: a closed finding says when and how it closed')
    # (2)
    if f.get('disposition') == 'remediate':
        if not f.get('owner') or not f.get('action') or not f.get('due'):
            errors.append(f'{where}: a remediation names its owner, its action, and its due date')
            continue
        limit = day(f['found']) + dt.timedelta(days=due_days[f['severity']])
        if day(f['due']) > limit and f.get('poam') not in (poam_any if closed else poam):
            errors.append(f'{where}: is due {f["due"]}, later than its {f["severity"]} severity allows ({limit})')
        if not closed and day(f['due']) < clock:
            errors.append(f'{where}: its remediation was due {f["due"]} and is still open')
    # (3)
    elif f.get('disposition') == 'mitigation':
        m = mitigations.get(f.get('mitigation'))
        if not m:
            errors.append(f'{where}: names mitigation {f.get("mitigation")}, which the inventory does not hold')
        elif m.get('entry') != f['inventory']:
            errors.append(f'{where}: mitigation {m["id"]} is for {m.get("entry")}, not {f["inventory"]}')
    else:
        errors.append(f'{where}: its disposition must be remediate or mitigation')

# (4) Modules not yet identified.
open_module = {f['inventory'] for f in findings if f.get('rule') == 'module-unlisted' and f.get('status') != 'closed'}
for eid, e in entries.items():
    mods = e.get('module') if isinstance(e.get('module'), list) else [e.get('module')]
    if 'unidentified' in mods and eid not in open_module:
        errors.append(f'{eid}: runs on an unidentified module with no open finding')
for eid in sorted(open_module):
    mods = entries.get(eid, {}).get('module')
    if eid in entries and 'unidentified' not in (mods if isinstance(mods, list) else [mods]):
        errors.append(f'{eid}: its module is now identified, so close its module finding')

# (5) Sources and the plan.
for s in reg.get('sources') or []:
    if not s.get('id') or not s.get('covers') or not s.get('runs'):
        errors.append(f'source {s.get("id")}: says what it covers and when it runs')
if 'noncompliance.yaml' not in kmp:
    errors.append('KMP Section 1: must name the non-compliant usage register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_n = sum(f.get('status') != 'closed' for f in findings)
print(f'Non-compliant cryptography: {len(findings)} findings, {open_n} open, each remediated by its due date '
      f'or held as an inventory mitigation, and every unidentified module covered')
