"""Hold each vulnerable pin in a training environment to VPMP Section 1's clock. AI-4.6.2.

The training pipeline runs this before it submits a run, and the monthly pin report runs
it over every training environment. It reads the environment's lock file, the open
findings Xray reports against that image, and the clock in infra/pipeline/training.yaml's
pin_clock, which repeats VPMP Section 1's table for AI training dependencies. A finding
counts against a pin only when it names the pinned version.

  A 3-day-triage or 3-day finding stops every new run on that pin at once. Runs already
  underway may finish.
  A 14-day or 60-day finding allows new runs until first seen plus its days, then stops them.
  A next-upgrade finding allows runs until the environment's next planned refresh, or
  first seen plus 180 days if that comes first.

Usage: python training_pins.py LOCK FINDINGS.json DATE [REFRESH_DATE]
DATE is the pipeline's run date. Prints each finding's deadline and exits 1 if any pin is
past its deadline, so the submission job fails.
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(os.path.dirname(HERE), 'training.yaml')
LOCK_LINE = re.compile(r'^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;\\]+)')


def load_clock():
    return yaml.safe_load(open(REGISTER, encoding='utf-8'))['pin_clock']


def norm(name):
    return name.lower().replace('_', '-')


def pinned(lock_text):
    return {norm(m.group(1)): m.group(2) for m in (LOCK_LINE.match(x.strip()) for x in lock_text.splitlines()) if m}


def deadline(finding, clock, refresh=None):
    tier = finding['tier']
    if tier not in clock:
        raise ValueError(f"{finding['package']}: tier {tier} is not on the clock")
    rule = clock[tier]
    first = dt.date.fromisoformat(str(finding['first_seen']))
    if rule.get('stop_new_runs'):
        return first
    end = first + dt.timedelta(days=rule['days'])
    if rule.get('until_refresh') and refresh:
        end = min(end, refresh)
    return end


def evaluate(lock_text, findings, today, clock, refresh=None):
    pins = pinned(lock_text)
    rows, blocked = [], []
    for f in findings:
        name = norm(f['package'])
        if pins.get(name) != str(f['version']):
            continue
        end = deadline(f, clock, refresh)
        stop = today >= end if clock[f['tier']].get('stop_new_runs') else today > end
        rows.append((name, f['version'], f['id'], f['tier'], end, stop))
        if stop:
            blocked.append(f"{name}=={f['version']}: {f['id']} ({f['tier']}) passed its deadline {end}, so no new run may start on it")
    return rows, blocked


if __name__ == '__main__':
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    today = dt.date.fromisoformat(sys.argv[3])
    refresh = dt.date.fromisoformat(sys.argv[4]) if len(sys.argv) == 5 else None
    rows, blocked = evaluate(open(sys.argv[1], encoding='utf-8').read(), json.load(open(sys.argv[2], encoding='utf-8')), today, load_clock(), refresh)
    for name, version, fid, tier, end, stop in rows:
        print(f"{name}=={version}  {fid}  {tier}  deadline {end}  {'STOPPED' if stop else 'allowed'}")
    for b in blocked:
        print(b, file=sys.stderr)
    sys.exit(1 if blocked else 0)
