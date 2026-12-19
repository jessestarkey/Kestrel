"""Check KESTREL's privacy requirements for the ML system. AI-1.2.1 to AI-1.2.3.

The rules, from the AI-1.2 design:
  (1) Each category's CCSD rows exist in the label set. A category is personal when one
      of its rows carries the General Privacy category or it draws on a PIA collection,
      and the file may not say otherwise. A category declared personal beyond that says
      why.
  (2) Every approved use case in the inventory reads at least one category. A use case
      whose tier answers name personal or vendor data reads a category that holds it.
  (3) Each category names an authority the PIA's legal finding covers, and a purpose.
  (4) Each category's technique is one the AISP allows. A technique other than none
      states its parameters, its utility floor, and the team it was set with, and
      differential privacy states epsilon and delta. A personal category with no
      technique names the requirement it is retained under, which must cite it.
  (5) Requirements are numbered PR-1 upward with no gap. Each cites regimes and
      categories that exist and an outcome in the SIP that verifies it. Every regime and
      every personal category is cited, and every vendor category is cited under the
      vendor rights regime.
  (6) The baseline's digest matches the regimes, categories, and requirements, so no
      requirement changes without a new approval. The privacy officer on the AI/ML
      Governance Review Board is a required signatory, and the approval cites a board
      decision and a date no later than the demo clock.

Run from the repository root: python tools/privacy/check_requirements.py [requirements.yaml]
With --digest, it prints the digest of the file's current content and does no checks.
"""
import datetime, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
req = yaml.safe_load(open(args[0] if args else os.path.join(HERE, 'requirements.yaml'), encoding='utf-8'))
TECHNIQUES = {'none', 'removal-masking', 'generalization', 'differential-privacy', 'blurring-cropping'}


def digest(data):
    """SHA-256 of the regimes, categories, and requirements, in a canonical JSON form."""
    body = {k: data.get(k) for k in ('regimes', 'categories', 'requirements')}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, default=str).encode('utf-8')).hexdigest()


if '--digest' in sys.argv:
    print(digest(req))
    sys.exit(0)

load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
labels = load('infra', 'catalog', 'labels.yaml')['rows']
pia = load('tools', 'privacy', 'pia.yaml')
inventory = load('tools', 'ai', 'use-cases.yaml')['use_cases']
board = load('tools', 'ai', 'board.yaml')['members']
outcomes = {o['id'] for o in json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['outcomes']}
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
collections = {c['id']: c for c in pia['collections']}
errors = []

regimes = {r['id'] for r in req.get('regimes') or []}
cats = {c['id']: c for c in req.get('categories') or []}
reqs = req.get('requirements') or []
cited = {}
for r in reqs:
    for c in r.get('categories') or []:
        cited.setdefault(c, set()).add(r['id'])

# (1) to (4)
for cid, c in cats.items():
    rows = c.get('ccsd_rows') or []
    if not rows or any(r not in labels for r in rows):
        errors.append(f'{cid}: every CCSD row must exist in the label set')
    col = c.get('pia_collection')
    if col and col not in collections:
        errors.append(f'{cid}: {col} is not a PIA collection')
    derived = any('General Privacy' in labels.get(r, {}).get('categories', []) for r in rows) or bool(col)
    if derived and not c.get('personal'):
        errors.append(f'{cid}: a privacy-labeled row or a PIA collection makes this category personal')
    if c.get('personal') and not derived and not c.get('why_personal'):
        errors.append(f'{cid}: a category declared personal beyond its labels says why')
    if not any(c.get('authority', '').startswith(a) for a in pia['authority']):
        errors.append(f"{cid}: the authority must be one the PIA's legal finding covers")
    if not c.get('purpose'):
        errors.append(f'{cid}: a category states its purpose')
    t = c.get('technique')
    if t not in TECHNIQUES:
        errors.append(f'{cid}: {t} is not a technique the AISP allows')
    elif t != 'none':
        if not all(c.get(k) for k in ('parameters', 'utility_floor', 'set_with')):
            errors.append(f'{cid}: a technique states its parameters, its utility floor, and who it was set with')
        if t == 'differential-privacy' and not all(w in str(c.get('parameters', '')).lower() for w in ('epsilon', 'delta')):
            errors.append(f'{cid}: differential privacy states epsilon and delta')
    elif c.get('personal') and c.get('retained_under') not in cited.get(cid, set()):
        errors.append(f'{cid}: personal data kept without a technique names a requirement that cites it')
    for u in c.get('use_cases') or []:
        if u not in {x['id'] for x in inventory}:
            errors.append(f'{cid}: {u} is not in the use case inventory')

# (2)
for u in inventory:
    if u.get('status') != 'approved':
        continue
    mine = [c for c in cats.values() if u['id'] in (c.get('use_cases') or [])]
    data = (u.get('criteria') or {}).get('data') or []
    if not mine:
        errors.append(f"{u['id']}: an approved use case reads at least one category")
    if 'personal' in data and not any(c.get('personal') for c in mine):
        errors.append(f"{u['id']}: its tier answers name personal data, so it reads a personal category")
    if 'vendor' in data and not any(c.get('vendor') for c in mine):
        errors.append(f"{u['id']}: its tier answers name vendor data, so it reads a vendor category")

# (5)
ids = [r.get('id') for r in reqs]
if ids != [f'PR-{n}' for n in range(1, len(ids) + 1)]:
    errors.append('requirements are numbered PR-1 upward with no gap or repeat')
for r in reqs:
    if not r.get('text') or not r.get('regimes') or not r.get('categories'):
        errors.append(f"{r.get('id')}: a requirement has text, regimes, and categories")
    if set(r.get('regimes') or []) - regimes or set(r.get('categories') or []) - set(cats):
        errors.append(f"{r.get('id')}: it cites a regime or category the file does not define")
    if r.get('verified_by') not in outcomes:
        errors.append(f"{r.get('id')}: it names an outcome in the SIP that verifies it")
used = {g for r in reqs for g in r.get('regimes') or []}
for g in regimes - used:
    errors.append(f'{g}: every regime is cited by a requirement')
for cid, c in cats.items():
    if c.get('personal') and not cited.get(cid):
        errors.append(f'{cid}: every personal category is cited by a requirement')
    if c.get('vendor') and not any(cid in r['categories'] and 'vendor-rights' in r['regimes'] for r in reqs):
        errors.append(f'{cid}: a vendor category is cited under the vendor rights regime')

# (6)
b = req.get('baseline') or {}
if b.get('digest') != digest(req):
    errors.append('the requirements changed since the baseline was approved. Approve a new version and record its digest')
privacy = next((m['holder'] for m in board if m['position'] == 'privacy'), None)
if not any(s.get('role') == 'Privacy officer' and s.get('holder') == privacy and s.get('required') for s in b.get('signatories') or []):
    errors.append("the board's privacy officer is a required signatory of the baseline")
if not re.fullmatch(r'CCB-(\d{4}-\d{3}|PENDING)', str(b.get('decision', ''))):
    errors.append('the baseline cites the board decision that approved it')
a = str(b.get('approved', ''))
if a != 'DATE-PENDING' and not (re.fullmatch(r'\d{4}-\d{2}-\d{2}', a) and datetime.date.fromisoformat(a) <= clock):
    errors.append('the baseline was approved on a date no later than the demo clock')
for h in b.get('history') or []:
    if h.get('version') == b.get('version') or h.get('digest') == b.get('digest'):
        errors.append('a superseded baseline keeps its own version and digest')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Privacy requirements {b['version']}: {len(reqs)} requirements over {len(cats)} categories and {len(regimes)} regimes, "
      f"{sum(bool(c.get('personal')) for c in cats.values())} categories personal, each with its technique or the requirement it is kept under, "
      'and the baseline digest matches')
