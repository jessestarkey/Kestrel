"""Check KESTREL's ASD STIG mapping. AP-3.3.1 to AP-3.3.3.

The rules:
  (1) Every rule in DISA's release, as extract.py recorded it with the zip's SHA-256, has
      exactly one entry in the mapping, and the mapping names no rule DISA did not publish.
  (2) A met rule names at least one implementation and says whether the scan decides it
      automatically or a reviewer decides it by hand. An automated rule names its
      sources: CWE IDs the SAST and DAST reports carry, or stage conformance settings.
      A manual rule names none, so it can never be counted as passing by the scan.
  (3) Each implementation a rule names exists: a requirement in the baseline register, a
      runtime baseline setting, a coding standard rule, or an implementation whose file
      or plan exists. Every listed implementation is used.
  (4) A not applicable rule states its rationale.
  (5) A deviation states its justification, compensating control, and the projects it
      covers, rests on an approved board decision, and expires no more than a year after
      approval and not before the demo clock. A lane's CCB-PENDING and DATE-PENDING
      placeholders pass until the coordinator records the decision.
  (6) Each STIG category maps onto the release gate's scale, the gate's model reads this
      input, and an open CAT I or CAT II finding blocks the release there.
  (7) ASP Section 5 names this mapping.

Run from the repository root: python infra/policy/asd-stig/check.py [mapping.yaml]
"""
import datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
POLICY = os.path.dirname(HERE)
INFRA = os.path.dirname(POLICY)
ROOT = os.path.dirname(INFRA)


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


m = load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'mapping.yaml'))
stig = json.load(open(os.path.join(HERE, m['stig']), encoding='utf-8'))
reqs = {r['id'] for r in load(os.path.join(ROOT, 'tools', 'requirements', 'requirements.yaml'))['requirements']
        if r.get('status', 'active') == 'active'}
baseline = {s['id']: s['enforced_by']['kind'] for s in load(os.path.join(INFRA, 'kubernetes', 'runtime-baseline', 'baseline.yaml'))['settings']}
std = load(os.path.join(POLICY, 'coding-standard', 'standard.yaml'))
cs = {r['id'] for part in ('prohibited', 'required', 'error_handling') for r in (std.get(part) or []) if isinstance(r, dict) and 'id' in r}
model = load(os.path.join(POLICY, 'release-risk', 'model.yaml'))
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
decisions = {d: dt.date.fromisoformat(t) for d, t in re.findall(r'^\| (CCB-\d{4}-\d{3}) \| (\d{4}-\d{2}-\d{2}) \|[^\n]*\| Approved \|', log, re.M)}
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) Coverage of DISA's release.
if not re.fullmatch(r'[0-9a-f]{64}', str(stig.get('source', {}).get('sha256', ''))):
    errors.append(f"{m['stig']}: records no SHA-256 of DISA's zip")
published = [r['stig_id'] for r in stig['rules']]
rules = m.get('rules') or {}
for i in published:
    if i not in rules:
        errors.append(f'{i}: DISA publishes it, and the mapping does not map it')
for i in rules:
    if i not in published:
        errors.append(f'{i}: is mapped, and DISA does not publish it in {m["stig"]}')

# (2) to (5) Each entry.
impls = m.get('implementations') or {}
used = set()
for i, e in rules.items():
    st = e.get('status')
    if st == 'met':
        by = e.get('by') or []
        if not by:
            errors.append(f'{i}: is met, and names nothing that meets it')
        for k in by:
            if re.fullmatch(r'APR-\d{3}', k):
                ok = k in reqs
            elif re.fullmatch(r'RB-\d{2}', k):
                ok = k in baseline
            elif re.fullmatch(r'CS-[A-Z]\d{2}', k):
                ok = k in cs
            else:
                ok = k in impls
                used.add(k)
            if not ok:
                errors.append(f'{i}: names {k}, which does not exist')
        src = e.get('sources') or {}
        if e.get('check') == 'automated':
            if not src.get('cwe') and not src.get('runtime'):
                errors.append(f'{i}: is automated, and names no CWE or stage setting the scan reads')
            for c in src.get('cwe') or []:
                if not isinstance(c, int) or c <= 0:
                    errors.append(f'{i}: {c!r} is not a CWE number')
            for r in src.get('runtime') or []:
                if r not in baseline:
                    errors.append(f'{i}: reads {r}, which is not a runtime baseline setting')
        elif e.get('check') == 'manual':
            if src:
                errors.append(f'{i}: is manual, so the scan must not decide it from any source')
        else:
            errors.append(f'{i}: check must be automated or manual')
    elif st == 'not_applicable':
        if len(str(e.get('rationale') or '').split()) < 8:
            errors.append(f'{i}: is not applicable, and states no rationale')
    elif st == 'deviation':
        for f in ('justification', 'compensating_control'):
            if len(str(e.get(f) or '').split()) < 8:
                errors.append(f'{i}: a deviation needs its {f}')
        if e.get('projects') != 'all' and not (isinstance(e.get('projects'), list) and e['projects']):
            errors.append(f'{i}: a deviation names the projects it covers, or all')
        exp = e.get('expires')
        if not isinstance(exp, dt.date):
            errors.append(f'{i}: a deviation needs an expiry date')
        elif exp < clock:
            errors.append(f'{i}: its deviation expired on {exp}, so it must be decided again')
        if e.get('decision') == 'CCB-PENDING' and e.get('approved') == 'DATE-PENDING':
            if isinstance(exp, dt.date) and exp > clock.replace(year=clock.year + 1):
                errors.append(f'{i}: its deviation would run more than a year')
        else:
            when = decisions.get(e.get('decision'))
            if not when:
                errors.append(f"{i}: {e.get('decision')!r} is not an approved board decision")
            elif e.get('approved') != when:
                errors.append(f"{i}: its approval date is not its decision's date, {when}")
            elif isinstance(exp, dt.date) and exp > when.replace(year=when.year + 1):
                errors.append(f'{i}: its deviation runs more than a year past its decision')
    else:
        errors.append(f'{i}: status must be met, not_applicable, or deviation')
for k, v in impls.items():
    if not os.path.exists(os.path.join(ROOT, str(v.get('ref')))):
        errors.append(f"{k}: its ref {v.get('ref')} does not exist")
for k in sorted(set(impls) - used):
    errors.append(f'{k}: is listed, and no rule names it')

# (6) The release gate.
sev = m.get('severity') or {}
if set(sev) != {'CAT I', 'CAT II', 'CAT III'} or any(s not in model['scale'] for s in sev.values()):
    errors.append("severity must map CAT I, CAT II, and CAT III onto the release gate's scale")
inp = next((i for i in model['inputs'] if i['id'] == 'asd_stig'), None)
if inp is None or inp.get('pending'):
    errors.append('the release gate must read the ASD STIG scan as a current input')
else:
    dq = model['disqualifying']
    for cat in ('CAT I', 'CAT II'):
        s = inp['map'].get(sev.get(cat))
        if not ((s == 'Critical' and 'asd_stig' in dq['critical_from']) or (s == 'High' and 'asd_stig' in dq['high_from'])):
            errors.append(f'an open {cat} finding must block the release at the gate')

# (7) The ASP.
sec5 = re.search(r'^## 5\. .*?(?=^## )', asp, re.M | re.S).group(0)
if 'infra/policy/asd-stig/mapping.yaml' not in sec5:
    errors.append('ASP Section 5 must name infra/policy/asd-stig/mapping.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
count = {s: sum(1 for e in rules.values() if e['status'] == s) for s in ('met', 'not_applicable', 'deviation')}
auto = sum(1 for e in rules.values() if e.get('check') == 'automated')
print(f"ASD STIG V{stig['version']}R{stig['release']}: {len(published)} rules mapped, {count['met']} met ({auto} scanned, "
      f"{count['met'] - auto} reviewed by hand), {count['not_applicable']} not applicable, {count['deviation']} under deviation, "
      f'with every implementation present and CAT I and CAT II blocking at the gate')
