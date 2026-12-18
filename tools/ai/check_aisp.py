"""Check the AI/ML Security Plan's periodic review record. AI-10.1.3.

The rules, from the AISP's Periodic Review and Revision section:
  (1) The ML Team lead owns the review, which is annual and held with the ISSM and the
      review board. The page states an annual cadence, and its revision triggers are
      the record's triggers word for word.
  (2) A review fell within a year of the plan's approval and within a year of each
      earlier review, and the latest is within the last year. None is after the clock.
  (3) Each review weighs every numbered section of the plan, saying for each what was
      revised or why it still holds, and names its reviewers and outcome.
  (4) Each trigger event names a listed trigger, and is answered by a version in the
      plan's history or by a recorded review on or after it.

Run from the repository root: python tools/ai/check_aisp.py [aisp-reviews.yaml]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AISP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def check(rec, aisp, clock):
    errors = []
    aisp = aisp.replace('\r\n', '\n')
    tail = aisp.split('## Periodic Review and Revision', 1)[-1]
    # (1) Ownership, cadence, and triggers.
    if rec.get('owner') != 'ML Team lead' or rec.get('cadence') != 'Periodic (Annual)' \
            or set(rec.get('reviewers') or []) != {'ISSM', 'AI/ML Governance Review Board'}:
        errors.append('(1) the ML Team lead reviews the plan each year, with the ISSM and the review board')
    if '**Review Cadence:** Annually' not in tail:
        errors.append('(1) the plan does not state an annual review cadence')
    listed = re.findall(r'^- (.+)$', tail.split('**Revision Triggers:**', 1)[-1].split('\n\n', 1)[0], re.M)
    if listed != rec.get('triggers'):
        errors.append('(1) the record\'s triggers differ from the plan\'s Revision Triggers')
    # (2) Cadence held.
    reviews = sorted(rec.get('reviews') or [], key=lambda r: day(r['date'], clock))
    last = day(rec['approved'], clock)
    for r in reviews:
        d = day(r['date'], clock)
        if d > clock:
            errors.append(f"(2) {r['id']} is dated after the clock")
        if (d - last).days > 366:
            errors.append(f"(2) {r['id']} fell more than a year after the review or approval before it")
        last = d
    if (clock - last).days > 366:
        errors.append(f'(2) the plan has had no review since {last}, more than a year ago')
    # (3) Each review is complete.
    sections = sorted(set(re.findall(r'^## (\d+)\. ', aisp, re.M)), key=int)
    for r in reviews:
        weighed = {str(k): v for k, v in (r.get('sections') or {}).items()}
        missing = [s for s in sections if not str(weighed.get(s, '')).startswith(('Revised. ', 'Unchanged. '))]
        if missing:
            errors.append(f"(3) {r['id']} does not weigh section {', '.join(missing)}, saying what was revised or why it still holds")
        if not r.get('by') or not r.get('with') or not r.get('outcome'):
            errors.append(f"(3) {r['id']} names no reviewer, attendees, or outcome")
    # (4) Each trigger event answered.
    history = set(re.findall(r'^\| ([0-9][0-9.]*) \| ', aisp.split('### Version History', 1)[-1].split('\n---', 1)[0], re.M))
    ids = {r['id']: day(r['date'], clock) for r in reviews}
    for e in rec.get('events') or []:
        a = str(e.get('answered_by'))
        if e.get('trigger') not in (rec.get('triggers') or []):
            errors.append(f"(4) the event of {e.get('date')} names no listed trigger")
        elif a not in history and not (a in ids and ids[a] >= day(e['date'], clock)):
            errors.append(f"(4) the event of {e.get('date')}, {e.get('what')}, is answered by no version or later review")
    return errors


if __name__ == '__main__':
    rec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'aisp-reviews.yaml'), encoding='utf-8'))
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = check(rec, open(AISP, encoding='utf-8').read(), clock)
    if errors:
        sys.exit('AISP review check failed:\n  ' + '\n  '.join(errors))
    print(f"AISP review: {len(rec['reviews'])} review records, each within the year and weighing every section, "
          f"and {len(rec['events'])} trigger events each answered")
