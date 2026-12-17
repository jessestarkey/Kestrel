"""Check the Continuous Monitoring Plan's reviews and trend analyses. CO-2.1.3.

The rules:
  (1) The ISSM reviewed the plan within the review cadence before the demo clock. Each
      review names a plan version in the plan's version history, dated no later than the
      review, and the last one read every metric the plan's Section 1 now holds.
  (2) Each change names its section of the plan, what was found, and what it proposes,
      under a unique id. Its decision is one the file defines, and an approved change
      names the AO's decision and its date, no earlier than the review.
  (3) Once the full plan is approved, an analysis falls within every analysis period
      after it, each recording the results reviewed and the changes proposed. Before
      then, none is due.
  (4) The plan's Section 5 and its Appendix point to this file, and Section 5 states the
      analysis period.

Run from the repository root: python tools/conmon/check_reviews.py [reviews.yaml [plan.md]]
"""
import datetime, json, os, re, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'conmon', 'reviews.yaml'), encoding='utf-8'))
plan = open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'tools', 'github', 'wiki', 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
day = lambda v: v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
errors = []
history = {v: day(d) for v, d in re.findall(r'^\| (\d+\.\d+) \| (\d{4}-\d{2}-\d{2}) \|', plan, re.M)}
section = lambda title: plan.split(f'## {title}', 1)[1].split('\n## ', 1)[0]
metrics = sum(1 for l in section('1. Monitoring Strategy and Metrics').splitlines()
              if l.startswith('| ') and l.count('|') == 7 and not l.startswith('| Focus Area'))

# (1) and (2) Reviews.
reviews = sorted(reg.get('reviews') or [], key=lambda r: day(r['date']))
if not reviews:
    errors.append('(1) no review of the plan is recorded')
else:
    last = reviews[-1]
    if day(last['date']) > clock or (clock - day(last['date'])).days > reg['review_days']:
        errors.append(f'(1) the last plan review, {last["date"]}, is not within {reg["review_days"]} days before the demo clock {clock}')
    if last.get('metrics_read') != metrics:
        errors.append(f'(1) the last review read {last.get("metrics_read")} metrics, but Section 1 holds {metrics}')
ids = []
for r in reviews:
    when = day(r['date'])
    if r.get('by') != reg['owner'] or not r.get('result'):
        errors.append(f'(1) the {when} review must be the ISSM\'s and record its result')
    v = str(r.get('plan_version'))
    if v not in history or history[v] > when:
        errors.append(f'(1) the {when} review names plan version {v}, which the history does not hold by then')
    for c in r.get('changes') or []:
        cid = c.get('id', '?')
        ids.append(cid)
        if [f for f in ('section', 'finding', 'proposal') if not c.get(f)] or f'## {c.get("section")}' not in plan:
            errors.append(f'(2) {cid}: needs a section of the plan, the finding, and the proposal')
        if c.get('decision') not in reg['decisions']:
            errors.append(f'(2) {cid}: decision must be one of {reg["decisions"]}')
        if c.get('decision') == 'approved' and (not c.get('ao_decision') or not c.get('decided') or day(c['decided']) < when):
            errors.append(f'(2) {cid}: approved without the AO\'s decision and its date')
for dup in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'(2) {dup}: two changes share the id')

# (3) Trend analyses.
full = reg.get('full_plan_approved')
analyses = sorted(reg.get('analyses') or [], key=lambda a: day(a['date']))
period = reg['analysis_months'] * 31
if full:
    start = day(full)
    marks = [start] + [day(a['date']) for a in analyses if day(a['date']) >= start]
    if (clock - marks[-1]).days > period:
        errors.append(f'(3) no trend analysis in the {reg["analysis_months"]} months before the demo clock {clock}')
    for a, b in zip(marks, marks[1:]):
        if (b - a).days > period:
            errors.append(f'(3) more than {reg["analysis_months"]} months passed between {a} and {b} without an analysis')
for a in analyses:
    if not a.get('results') or 'proposed' not in a or day(a['date']) > clock:
        errors.append(f'(3) the {a.get("date")} analysis must record the results reviewed and the changes proposed, by the demo clock')
if not full and analyses:
    errors.append('(3) an analysis is recorded, but the full plan\'s approval date is not')

# (4) The plan points here.
s5 = ' '.join(section('5. Trend Analysis and Cadence Adjustment').split())
appx = section('Appendix: Live Records')
link = 'tools/conmon/reviews.yaml'
if link not in s5 or link not in appx or 'every six months' not in s5:
    errors.append('(4) the plan\'s Section 5 and Appendix must link the review record, and Section 5 must state the six-month analysis')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
last = reviews[-1]
print(f"Plan {last['plan_version']} reviewed on {last['date']} over all {metrics} metrics, with {len(last.get('changes') or [])} changes "
      f"before the AO, and {len(analyses)} trend analyses{'' if full else ', the first due six months after the full plan is approved'}")
