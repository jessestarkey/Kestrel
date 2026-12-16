"""Check KESTREL's application security requirements. AP-1.3.1 to AP-1.3.4.

The rules, from the AP-1.3 design and ASP Section 2:
  (1) Each requirement has a unique number of the form APR-NNN, an area, a statement, and
      the test that proves it. Its ASVS sections exist in the threat modeling library's
      copy of ASVS 5.0, and its controls are allocated below. A withdrawn requirement
      keeps its number and names its reason and the change that withdrew it.
  (2) Each allocated control is in the approved control set the SCTM builds, and is
      neither removed nor not applicable. Each has at least one active requirement
      standing behind it, so a control with none is a failure rather than a silence.
  (3) Every modeled threat is met. For each threat model the register lists as modeled,
      an abuse case keyed by an ASVS section is cited by an active requirement or listed
      as held by another outcome. An abuse case keyed by a control, and each Critical or
      High risk category in the model's design gate snapshot, is listed with the active
      requirements or the existing outcome that mitigates it.
  (4) The requirement set matches the digest of its latest approved baseline or change,
      and each change names its approver and decision. A change made without approval
      therefore fails until it is approved and recorded.

Run from the repository root: python tools/requirements/check.py [requirements.yaml]
"""
import glob, importlib.util, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reqs as R  # noqa: E402

ROOT = R.ROOT
data = R.load(sys.argv[1] if len(sys.argv) > 1 else None)
TM = os.path.join(ROOT, 'threat-models')
AREAS = {'Authentication', 'Authorization', 'Sessions', 'Input', 'Output', 'Logging', 'Cryptography'}
errors = []

library = open(os.path.join(TM, 'models', 'central-security-repo', 'libraries', '02-abuse-and-reqs-lib.yml'), encoding='utf-8').read()
SECTIONS = set(re.findall(r'"ASVS (V\d+\.\d+): ', library))
OUTCOMES = {o['id'] for o in json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['outcomes']}

spec = importlib.util.spec_from_file_location('sctm_build', os.path.join(ROOT, 'tools', 'sctm', 'build.py'))
sctm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sctm)
in_set = {r['control']: r['designation'] for r in sctm.matrix}

allocated = [a.get('control') for a in data.get('allocation') or []]
reqs = data.get('requirements') or []
active = R.active(data)
change_versions = {c.get('version') for c in data.get('changes') or []}

# (1) Requirements.
ids = [r.get('id') for r in reqs]
for r in reqs:
    where = r.get('id') or '(no id)'
    if not re.fullmatch(r'APR-\d{3}', str(where)) or ids.count(where) != 1:
        errors.append(f'{where}: needs a unique number of the form APR-NNN')
    for f in ('area', 'statement', 'test', 'asvs', 'controls'):
        if not r.get(f):
            errors.append(f'{where}: missing {f}')
    if r.get('area') and r['area'] not in AREAS:
        errors.append(f'{where}: area {r["area"]} is not one of {sorted(AREAS)}')
    for s in r.get('asvs') or []:
        if s not in SECTIONS:
            errors.append(f'{where}: ASVS {s} is not a section of ASVS 5.0 in the threat modeling library')
    for c in r.get('controls') or []:
        if c not in allocated:
            errors.append(f'{where}: cites {c}, which is not allocated to applications')
    if r.get('level', 2) not in (2, 3):
        errors.append(f'{where}: level must be 2 or 3')
    status = r.get('status', 'active')
    if status == 'withdrawn':
        if not r.get('reason') or r.get('withdrawn_in') not in change_versions:
            errors.append(f'{where}: a withdrawn requirement names its reason and the recorded change that withdrew it')
    elif status != 'active':
        errors.append(f'{where}: status must be active or withdrawn')

# (2) Allocation.
for c in allocated:
    if allocated.count(c) != 1:
        errors.append(f'{c}: allocated twice')
    if in_set.get(c) in (None, 'Removed', 'Not applicable'):
        errors.append(f'{c}: is not in the approved control set the SCTM builds')
    if not any(c in r.get('controls', []) for r in active):
        errors.append(f'{c}: is allocated to applications, but no active requirement stands behind it')

# (3) Modeled threats.
threats = data.get('threats') or {}
held = threats.get('asvs_held_elsewhere') or {}
by_control = threats.get('controls') or {}
by_category = threats.get('categories') or {}
cited = {s for r in active for s in r.get('asvs', [])}
active_ids = {r['id'] for r in active}


def disposition(where, d):
    if not d or not (d.get('requirements') or d.get('outcome')):
        errors.append(f'{where}: names neither requirements nor an outcome that mitigates it')
        return
    for i in d.get('requirements') or []:
        if i not in active_ids:
            errors.append(f'{where}: names {i}, which is not an active requirement')
    if d.get('outcome') and (d['outcome'] not in OUTCOMES or not d.get('why')):
        errors.append(f'{where}: names {d["outcome"]}, which must be a SADD outcome with a reason')


for key, d in held.items():
    disposition(key, d)
register = yaml.safe_load(open(os.path.join(TM, 'register.yaml'), encoding='utf-8'))
modeled = 0
for m in register.get('models') or []:
    if m.get('status') != 'modeled':
        continue
    modeled += 1
    path = os.path.join(TM, m['model'], '02-abuse-and-reqs.yml')
    cases = (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('abuse_cases') or {}
    for key in cases:
        head = key.split(':', 1)[0].strip()
        sec = re.fullmatch(r'ASVS (V\d+\.\d+)', head)
        if sec:
            if sec[1] not in cited and key not in held:
                errors.append(f'{m["id"]}: abuse case "{key}" has no active requirement citing {sec[1]}')
        elif head in by_control:
            disposition(f'{m["id"]}: abuse case "{key}"', by_control[head])
        else:
            errors.append(f'{m["id"]}: abuse case "{key}" is not listed under threats.controls')
    snap = (m.get('gate') or {}).get('snapshot')
    if snap:
        for risk in json.load(open(os.path.join(TM, snap), encoding='utf-8')).get('risks') or []:
            if risk.get('severity') in ('critical', 'high'):
                cat = risk['category']
                if cat not in by_category:
                    errors.append(f'{m["id"]}: {risk["severity"]} risk category {cat} has no requirement or outcome listed')
for cat, d in by_category.items():
    disposition(f'category {cat}', d)

# (4) Baseline and changes.
base = data.get('baseline') or {}
for k in ('version', 'approved_by', 'decision', 'date', 'digest'):
    if not base.get(k):
        errors.append(f'baseline: missing {k}')
for c in data.get('changes') or []:
    if not all(c.get(k) for k in ('version', 'date', 'summary', 'approved_by', 'decision', 'digest')):
        errors.append(f'change {c.get("version")}: names its summary, approver, decision, and digest')
if R.digest(reqs) != R.approved(data):
    errors.append('the requirement set differs from its latest approved digest. Record the change and its approval in changes, '
                  f'with digest {R.digest(reqs)}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Application security requirements: {len(active)} active, standing behind all {len(allocated)} allocated controls, '
      f'meeting every modeled threat in {modeled} threat model(s), and matching approved baseline {base["version"]}'
      + (f' with {len(data.get("changes") or [])} change(s)' if data.get('changes') else ''))
