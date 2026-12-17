"""Check the SSP's periodic reviews. GV-5.3.3.

The rules:
  (1) The ISSM reviewed the SSP within the cadence before the demo clock, and the SSP's
      Section 9 states the annual cadence.
  (2) Each review names an SSP version in the SSP's version history, dated no later than
      the review, and records its scope and result.
  (3) Each proposed change has a unique id, says where and what was found, proposes a
      change, and names a file that exists. Its status is one the file defines. A made
      change names the later SSP version that made it, and a declined one its reason.

Run from the repository root: python tools/ssp/check_reviews.py [reviews.yaml]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'reviews.yaml'), encoding='utf-8'))
ssp = open(os.path.join(ROOT, 'docs', '06-ssp', 'index.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
day = lambda v: v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
history = {v: day(d) for v, d in re.findall(r'^\| (\d+\.\d+(?:\.\d+)?) \| (\d{4}-\d{2}-\d{2}) \|', ssp, re.M)}
errors = []

reviews = sorted(reg.get('reviews') or [], key=lambda r: day(r['date']))
every = reg['cadence_days']
s9 = ssp.split('## 9. Periodic Review and Revision', 1)[-1].split('\n## ', 1)[0]
if every > 365 or '**Review Cadence:** Annually' not in s9:
    errors.append('(1) the SSP is reviewed at least each year, and its Section 9 must say so')
if not reviews:
    errors.append('(1) no SSP review is recorded')
elif day(reviews[-1]['date']) > clock or (clock - day(reviews[-1]['date'])).days > every:
    errors.append(f'(1) the last SSP review, {reviews[-1]["date"]}, is not within {every} days before the demo clock {clock}')
ids = []
for r in reviews:
    when = day(r['date'])
    if r.get('by') != reg['owner']:
        errors.append(f'(1) the {when} review must be the ISSM\'s')
    v = str(r.get('ssp_version'))
    if v not in history or history[v] > when:
        errors.append(f'(2) the {when} review names SSP {v}, which the version history does not hold by then')
    if not r.get('scope') or not r.get('result'):
        errors.append(f'(2) the {when} review must record its scope and result')
    for c in r.get('changes') or []:
        cid = c.get('id', '?')
        ids.append(cid)
        if [f for f in ('where', 'finding', 'proposal', 'file') if not c.get(f)]:
            errors.append(f'(3) {cid}: needs where, the finding, the proposal, and the file')
        elif not os.path.exists(os.path.join(ROOT, c['file'])):
            errors.append(f'(3) {cid}: names {c["file"]}, which does not exist')
        if c.get('status') not in reg['statuses']:
            errors.append(f'(3) {cid}: status must be one of {reg["statuses"]}')
        if c.get('status') == 'made':
            mv = str(c.get('made_in'))
            if mv not in history or history[mv] < when:
                errors.append(f'(3) {cid}: made, but names no later SSP version that made it')
        if c.get('status') == 'declined' and not c.get('reason'):
            errors.append(f'(3) {cid}: declined without a reason')
for dup in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'(3) {dup}: two changes share the id')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
last = reviews[-1]
open_n = sum(1 for c in last.get('changes') or [] if c['status'] == 'proposed')
print(f"SSP {last['ssp_version']} reviewed on {last['date']} by the ISSM, with {len(last.get('changes') or [])} changes recorded and {open_n} still proposed")
