"""Check the evidence for an assessment cycle before it opens. CO-1.3.3, under Continuous
Monitoring Plan Section 4.

Ahead of each cycle in the assessment calendar (tools/compliance/assessments.yaml), the
ISSOs check the evidence repository against the controls the cycle covers. The report
puts every control in the cycle in one of three states, using the same windows as
freshness.py, so the two never judge a record differently:
  missing   no evidence record supports it, which is a collection gap
  stale     every record that supports it has passed its window, which is a cadence problem
  current   at least one record inside its window supports it
Missing and stale controls are listed apart, since they go to different owners: a gap to
the activity that should have filed, a stale record to the cycle that should have run.

Automation cannot tell whether a record shows what it is tagged as showing, so an ISSO
then samples the cycle's records by hand, and files the result in quality.yaml. The
rules --check holds:
  (1) Every review names the calendar's cycles it covers, usually every cycle opening on
      one day, is dated on or before the clock and at least lead_days before they open,
      and is made by an ISSO.
  (2) It samples at least sample_size records, each an evidence record that exists and
      supports a control the cycle covers, and each sample is judged shows or
      does-not-show. A does-not-show sample names the follow-up task that fixes it.
  (3) It records the missing and stale counts the report gave on its date.
  (4) No cycle in reach is left without its review once its lead_days have begun.

Run from the repository root:
    python tools/evidence/completeness.py [CYCLE]   # the report, for CYCLE or the next cycle to open
    python tools/evidence/completeness.py --check [quality.yaml]
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'compliance'))
import freshness as F  # noqa: E402
import check_assessments as A  # noqa: E402
from collect import conmon  # noqa: E402


def load_calendar():
    reg = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'compliance', 'assessments.yaml'), encoding='utf-8'))
    sctm = A.sctm_rows(open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read())
    cal = A.calendar(reg, sctm)
    for c in cal:
        c['opens'] = c['opens'] if isinstance(c['opens'], dt.date) else dt.date.fromisoformat(str(c['opens']))
    return {c['id']: c for c in cal}, reg


def report(cycle, records, cadence, ato, today):
    """The cycle's controls as missing, stale, or current, from the evidence records."""
    rep = F.report([], records, sorted(cycle['controls']), cadence, ato, today)
    return {'cycle': cycle['id'], 'opens': cycle['opens'].isoformat(), 'as_of': today.isoformat(),
            'missing': rep['controls']['missing'], 'stale': rep['controls']['stale'], 'current': rep['controls']['current'],
            'stale_records': rep['stale_records']}


def next_cycle(cal, today):
    """The next cycle to open after today, the ATO assessment included."""
    ahead = sorted((c for c in cal.values() if c['opens'] > today), key=lambda c: (c['opens'], c['id']))
    return ahead[0] if ahead else None


def check(q, cal, manifest, isso_names, today):
    errors = []
    by_record = {m['record']: m for m in manifest}
    lead, size = q['lead_days'], q['sample_size']
    reviewed = set()
    for r in q.get('reviews') or []:
        ids = r.get('cycles') or []
        cid = ', '.join(ids) or 'no cycle'
        when = today if r.get('date') == 'DATE-PENDING' else r.get('date')
        when = when if isinstance(when, dt.date) else dt.date.fromisoformat(str(when))
        # (1) One review may cover every cycle opening on the same day.
        if not ids or any(i not in cal for i in ids):
            errors.append(f'(1) a review names {cid}, which is not a set of cycles in the assessment calendar')
            continue
        reviewed |= set(ids)
        opens = min(cal[i]['opens'] for i in ids)
        c = {'controls': sorted({x for i in ids for x in cal[i]['controls']})}
        if when > today or (opens - when).days < lead:
            errors.append(f"(1) the review for {cid} is dated {when}, not on or before the clock and {lead} days before {opens}")
        if r.get('reviewer') not in isso_names:
            errors.append(f"(1) the review for {cid} was made by {r.get('reviewer')}, who is not an ISSO")
        # (2)
        samples = r.get('samples') or []
        if len(samples) < size:
            errors.append(f'(2) the review for {cid} samples {len(samples)} records, fewer than {size}')
        for s in samples:
            m = by_record.get(s.get('record'))
            if not m or not set(m['controls']) & set(c['controls']):
                errors.append(f"(2) the review for {cid} samples {s.get('record')}, which supports no control in its cycles")
            if s.get('result') not in ('shows', 'does-not-show'):
                errors.append(f"(2) the sample of {s.get('record')} is judged {s.get('result')!r}, not shows or does-not-show")
            elif s['result'] == 'does-not-show' and not s.get('follow_up'):
                errors.append(f"(2) the sample of {s.get('record')} does not show its control and names no follow-up task")
        # (3)
        if not isinstance(r.get('missing'), int) or not isinstance(r.get('stale'), int):
            errors.append(f'(3) the review for {cid} does not record the report\'s missing and stale counts')
    # (4) Every cycle from the first in scope whose review window has begun has its review.
    first = q['first_cycle_opens'] if isinstance(q['first_cycle_opens'], dt.date) else dt.date.fromisoformat(str(q['first_cycle_opens']))
    for c in cal.values():
        due = c['opens'] - dt.timedelta(days=lead)
        if c['opens'] >= first and c['id'] not in reviewed and due < today:
            errors.append(f"(4) the review for {c['id']} was due by {due}")
    return errors


def sources():
    clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    cal, reg = load_calendar()
    issos = [n.strip() for n in reg['assessors']['isso']['name'].split(',', 1)[1].replace(' and ', ', ').split(',') if n.strip()]
    return clock, cal, issos


if __name__ == '__main__':
    argv = sys.argv[1:]
    clock, cal, issos = sources()
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), os.path.join(HERE, 'quality.yaml'))
        q = yaml.safe_load(open(path, encoding='utf-8'))
        # The manifest is read only when a review samples records, so the check does not
        # wait on the evidence check while no review is filed.
        errs = check(q, cal, F.manifest() if q.get('reviews') else [], issos, clock)
        if errs:
            sys.exit('Evidence completeness check failed:\n  ' + '\n  '.join(errs))
        nxt = next_cycle({k: v for k, v in cal.items() if v['opens'] >= dt.date.fromisoformat(str(q['first_cycle_opens']))}, clock)
        print(f"Evidence completeness: {len(q.get('reviews') or [])} cycle reviews filed, each by an ISSO with {q['sample_size']} samples or more. "
              f"The next is due {q['lead_days']} days before {nxt['id']} opens on {nxt['opens']}")
        sys.exit(0)
    named = next((a for a in argv if not a.startswith('--')), None)
    cycle = cal[named] if named else next_cycle(cal, clock)
    rep = report(cycle, F.manifest(), conmon(), F.ato_date(), clock)
    print(json.dumps(rep, indent=1))
    print(f"{rep['cycle']}, opening {rep['opens']}: {len(rep['missing'])} controls with no evidence, "
          f"{len(rep['stale'])} with only stale evidence, {len(rep['current'])} current", file=sys.stderr)
