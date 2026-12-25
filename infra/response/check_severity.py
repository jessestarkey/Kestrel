"""Check KESTREL's severity model and AI incident taxonomy. RS-2.5.1 and RS-2.5.2, under
IRP Section 2.

The rules:
  (1) The model. Every floor is a tier the model defines, and the compromise floors name
      exactly the mission criticality ratings the criticality register uses.
  (2) IRP Section 2's severity table. Each statement in its "Any of these" column, scored by
      severity.py as a confirmed incident, lands in that row's severity. An unconfirmed
      detection scores one level lower, and the override rule matches the IRP's text.
  (3) The AI taxonomy. Its types are exactly the IRP's AI table, each usual severity matches
      the table's cell, and the model's floors give the cell's lowest and highest number.
  (4) Each AI type names its runbook, which answers that type, and the SADD outcomes or
      activities that detect it, or who declares it.
  (5) The record carries the inputs, the AI type, and the override reason.

Run from the repository root:
    python infra/response/check_severity.py [severity] [irp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import severity as sev  # noqa: E402

args = sys.argv[1:] + [None] * 2
M = yaml.safe_load(open(args[0] or os.path.join(HERE, 'severity.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
CRIT = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'criticality.yaml'), encoding='utf-8'))
RB = {r['id']: r for r in yaml.safe_load(open(os.path.join(HERE, 'runbooks.yaml'), encoding='utf-8'))['runbooks']}
SADD = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(ROOT, 'docs', '03-sadd', '*.md')))
errors = []

sec2 = re.search(r'^## 2\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec2 = sec2.group(0) if sec2 else ''

# (1) The model.
tiers = set(M.get('tiers') or [])
inp = M.get('inputs') or {}
floors = []
for name, values in inp.items():
    for k, v in values.items():
        floors += list(v.values()) if isinstance(v, dict) else [v]
if tiers != {1, 2, 3, 4} or not set(floors) <= tiers:
    errors.append('the model: every floor must be one of the tiers 1 to 4')
ratings = {s['rating'] for s in CRIT['systems']} | {s['rating'] for s in CRIT.get('stores') or [] if 'rating' in s}
if set((inp.get('event') or {}).get('compromise') or {}) != ratings:
    errors.append(f"the model: compromise floors must name the ratings {sorted(ratings)}")

# (2) The severity table, statement by statement, as confirmed incidents.
STATEMENTS = {
    'Can affect an airborne aircraft or flight control': {'event': 'blocked', 'aircraft': 'can-affect-airborne'},
    'Confirmed compromise of a mission-critical asset': {'event': 'compromise', 'mission_criticality': 'mission-critical'},
    'Confirmed loss of partner data or personal information': {'event': 'compromise', 'mission_criticality': 'administrative', 'data': 'partner-data-lost'},
    'Confirmed compromise of a mission-essential asset': {'event': 'compromise', 'mission_criticality': 'mission-essential'},
    'Confirmed exposure of CUI inside the boundary': {'event': 'compromise', 'mission_criticality': 'administrative', 'data': 'cui-exposed'},
    'An AI agent acting outside its approved scope': {'event': 'blocked', 'ai_type': 'AI agent misuse'},
    'Confirmed compromise confined to mission-support or administrative assets': {'event': 'compromise', 'mission_criticality': 'mission-support'},
    'A malicious event blocked before it took effect': {'event': 'blocked'},
    'A touch of any decoy or canary credential': {'event': 'deception-trigger'},
    'A policy violation with no compromise': {'event': 'policy-violation'},
}
rows = re.findall(r'^\| ([1-4]) \| ([^|]+?) \|', sec2, re.M)
if sorted(int(r[0]) for r in rows) != [1, 2, 3, 4]:
    errors.append('IRP Section 2: the severity table must have one row for each of 1 to 4')
for level, cell in rows:
    for st in [s.strip().rstrip('.') for s in re.split(r'(?<=\.) ', cell)]:
        if st not in STATEMENTS:
            errors.append(f'IRP Section 2: severity {level} states {st!r}, which this check cannot score')
            continue
        try:
            got = sev.score(dict(STATEMENTS[st], confidence='confirmed'), M)['severity']
        except ValueError as e:
            errors.append(f'the model cannot score {st!r}: {e}')
            continue
        if got != int(level):
            errors.append(f'the model scores {st!r} as severity {got}, but IRP Section 2 says {level}')
if (M.get('confidence') or {}).get('unconfirmed') != 1 or 'cannot yet confirm is scored one level lower' not in sec2:
    errors.append('confidence: an unconfirmed detection scores one level lower, as IRP Section 2 says')
ov = M.get('override') or {}
if f"{ov.get('raise')} may raise a severity. Only {str(ov.get('lower', '')).lower()} may lower one" not in sec2:
    errors.append("override: who may raise and lower a severity must match IRP Section 2")

# (3) and (4) The AI taxonomy.
block = sec2.split('**AI incident types.**', 1)[-1].split('\n\n**', 1)[0]
table = {m.group(1): m.group(3) for m in re.finditer(r'^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|\s*$', block, re.M)
         if m.group(1) != 'Incident type' and not set(m.group(1)) <= {'-'}}
types = {t['type']: t for t in M.get('ai_types') or []}
for t in sorted(set(table) ^ set(types)):
    errors.append(f"AI type {t!r}: is in {'the IRP' if t in table else 'the model'} only")
titles = set(re.findall(r'^### [A-Z]{2}-\d+\.\d+: (.+)$', SADD, re.M)) | set(re.findall(r'^- \*\*[A-Z]{2}-\d+\.\d+\.\d+: (.+?)\*\*', SADD, re.M))
for name, t in types.items():
    if name in table and str(t.get('irp_text')) != table[name]:
        errors.append(f'{name}: usual severity {t.get("irp_text")!r} differs from the IRP cell {table[name]!r}')
    nums = [int(n) for n in re.findall(r'\b[1-4]\b', str(t.get('irp_text')))]
    model = [t['severity']] + list((t.get('raised_if') or {}).values())
    if not nums or (min(nums), max(nums)) != (min(model), max(model)) or max(model) != t['severity']:
        errors.append(f'{name}: the model gives {sorted(set(model))}, but the IRP cell says {sorted(set(nums))}')
    rb = RB.get(t.get('runbook'))
    if not rb or rb.get('class') != 'ai' or rb.get('incident_type') != name:
        errors.append(f"{name}: runbook {t.get('runbook')} is not the AI runbook for this type")
    if not t.get('detected_by') and not t.get('declared_by'):
        errors.append(f'{name}: names no detecting outcome and no one who declares it')
    for d in t.get('detected_by') or []:
        if d not in titles:
            errors.append(f'{name}: detected by {d!r}, which is no SADD outcome or activity')

# (5) The record.
rf = M.get('record_fields') or {}
for f in ('severity', 'inputs', 'ai_type', 'reason'):
    if not rf.get(f):
        errors.append(f'record_fields: the record must carry {f}')
if rf.get('reason') != ov.get('reason_field'):
    errors.append('record_fields: the override reason is the field the override rule names')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(floors)} severity floors, {len(rows)} IRP severity rows scored as the IRP states, and {len(types)} AI incident types mapped')
