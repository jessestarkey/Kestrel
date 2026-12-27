"""Hold every Implemented row of the SCTM to its operating record. SAR-2030-007, under GV-5.9.

The board marks an outcome Done when its work is built. A control reads Implemented only
when its record also shows it running, under the rule in operating.py. This check reads
the matrix page itself, so a row edited by hand is caught as well as a build that drifts:
  (1) An Implemented row links at least one evidence record, and each record it links
      exists in the repository.
  (2) The operating record shows the control running: each periodic activity behind its
      evidence has completed a cycle, and any record the control itself needs exists,
      such as a reported penetration test or restore-tested backups.
  (3) A row the program holds through an outcome its SADD mapping does not yet list
      (HELD_BY in dispositions.py) names that outcome, and the gap register lists it for
      the next SADD revision.
  (4) An Implemented row describes what the system does, so its narrative carries no
      future tense (ASR-2030-01-F10).
  (5) Every standing Other Than Satisfied determination in determinations.yaml rests on a
      delivery filed in the repository, names what tracks it, and appears in its row with
      each of those items, so Implemented is never read as a determination (SCA-2030-07,
      observation O-1).

Run from the repository root: python tools/sctm/check_status.py [sctm.md]
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import operating  # noqa: E402
import yaml  # noqa: E402
from dispositions import HELD_BY  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '05-sctm', 'index.md')
text = open(path, encoding='utf-8').read()
record = operating.Record()
errors, implemented = [], 0
FUTURE = re.compile(r'\b(?:will|shall)\b', re.I)

rows = {}
for line in text.splitlines():
    if re.match(r'^\| [A-Z]{2}-\d', line):
        cells = [c.strip() for c in line.replace('\\|', '\x00').split('|')[1:-1]]
        if len(cells) == 5:
            rows[cells[0]] = {'status': cells[3], 'narrative': cells[4]}

for cid, r in rows.items():
    links = re.findall(r'\]\(https://github\.com/jessestarkey/Kestrel/blob/main/(evidence/(?:[A-Z]{2}/[A-Z]{2}-\d+/[A-Z]{2}-[\d.]+/)?([A-Z]{2}-[\d.]+)/README\.md)\)', r['narrative'])
    if r['status'] == 'Implemented':
        implemented += 1
        # (1) Evidence.
        for rel, _ in links:
            if not os.path.exists(os.path.join(ROOT, rel)):
                errors.append(f'{cid}: links evidence {rel}, which does not exist')
        # (2) The operating record.
        for gap in record.gaps(cid, [a for _, a in links]):
            errors.append(f'{cid}: reads Implemented, but {gap}')
        # (4) Present tense.
        if FUTURE.search(r['narrative']):
            errors.append(f"{cid}: reads Implemented, but its narrative says {FUTURE.search(r['narrative']).group(0)!r}, so write it in present tense")
    # (3) Owners named outside the SADD.
    if cid in HELD_BY and f"(`{HELD_BY[cid][0]}`) as the outcome that holds it" not in r['narrative']:
        errors.append(f'{cid}: must name {HELD_BY[cid][0]}, the outcome the program holds it through')

held = text.split('**Owners named outside the SADD', 1)[1].split('\n---', 1)[0] if '**Owners named outside the SADD' in text else ''
for cid, (o, _, _) in HELD_BY.items():
    if cid in rows and not re.search(rf'^\| {re.escape(cid)} \|[^\n]*\| {re.escape(o)} \|', held, re.M):
        errors.append(f'{cid}: the gap register must list it as held by {o}, for the next SADD revision')

# (5) Standing determinations.
DET = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'determinations.yaml')
for d in (yaml.safe_load(open(DET, encoding='utf-8')) or {}).get('determinations') or []:
    cid = d.get('control')
    if not str(d.get('record', '')).startswith('evidence/') or not os.path.exists(os.path.join(ROOT, d['record'])):
        errors.append(f"{cid}: its determination must rest on the SCA's delivery, filed under evidence/")
    if not d.get('tracked_by') or not d.get('weakness') or not d.get('cycle') or not d.get('date'):
        errors.append(f'{cid}: its determination needs its cycle, date, weakness, and what tracks it')
    n = (rows.get(cid) or {}).get('narrative', '')
    if cid in rows and ('**Assessment:** The SCA determined it Other Than Satisfied' not in n or any(x not in n for x in d.get('tracked_by') or [])):
        errors.append(f'{cid}: the SCA holds it Other Than Satisfied, so its row must carry the determination and each item that tracks it')

if not rows:
    errors.append('the matrix has no rows')
if errors:
    print('\n'.join(errors[:40]))
    sys.exit(1)
print(f'{implemented} Implemented controls each link evidence, show their operating record, and read in present tense, '
      f'and {len(HELD_BY)} owners named outside the SADD are listed for its next revision')
