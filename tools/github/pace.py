"""Keep the demo clock in step with the plan, so the work fits each phase's window.

The demo clock in tools/clock.json dates every record. It must advance only as fast as
the work does, or a phase's window runs out with its activities unbuilt. This reads the
current phase's window from the Security Implementation Plan, the activities Done from
progress.json, and the recurring cycles on the board, and reports:

  - the phase's activities remaining and the days left in its window, or once the phase
    is Done, the earlier activities carried past their phases and the days to CARRIED_TO,
  - once no activity is open anywhere, the operations stops in issues.py's OPERATIONS,
    with next N giving the next stop whatever N is,
  - the date to set the clock to after a batch of N activities, at the pace that would
    finish the phase on its last day,
  - whether the clock has kept to the pace set at the last re-baseline, and
  - any recurring cycle whose due date the clock has passed without its record.

Usage (from the kestrel repo root):
    python tools/github/pace.py            report
    python tools/github/pace.py next N     the clock date after a batch of N activities
    python tools/github/pace.py baseline   record today's clock, Done count, and pace in
                                           clock.json, after the plan is re-baselined
    python tools/github/pace.py --check    fail if the clock is past the phase's end with
                                           activities remaining, more than a week ahead of
                                           the baseline's pace, or past a cycle without its
                                           record
"""
import datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import issues as I  # noqa: E402

day = dt.date.fromisoformat
CLOCK = os.path.join(ROOT, 'tools', 'clock.json')
clock_rec = json.load(open(CLOCK, encoding='utf-8'))
clock = day(clock_rec['as_of'])
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
progress = json.load(open(I.PROGRESS, encoding='utf-8'))
phase = I.CURRENT_PHASE
start, end = day(I.PHASE_START[phase]), day(I.PHASES[phase][1])

planned = [k for k, a in deps['activities'].items() if a['phase'] == phase]
done = [k for k in planned if (progress.get(k) or {}).get('status') in ('Done', 'Closed')]
remaining = len(planned) - len(done)

# Once the current phase is Done, any earlier activity still open was carried past its
# phase. It is paced against the date the SIP's re-baseline carried it to.
carried = [k for k, a in deps['activities'].items() if a['phase'] < phase
           and (progress.get(k) or {}).get('status') not in ('Done', 'Closed')]
window = f'Phase {phase}'
if not remaining and carried:
    if not getattr(I, 'CARRIED_TO', None):
        sys.exit(f'{len(carried)} activities are open past their phases, and issues.py sets no CARRIED_TO date')
    planned = [k for k, a in deps['activities'].items() if a['phase'] <= phase]
    done = [k for k in planned if k not in carried]
    remaining = len(carried)
    start, end = day(I.PHASES[phase][1]) + dt.timedelta(days=1), day(I.CARRIED_TO)
    window = 'the carried work'

# Once no activity is open anywhere, the clock moves between the operations stops in
# issues.py, each the date its closing work is due. No activity pace applies.
stops = [day(d) for d, _ in getattr(I, 'OPERATIONS', [])]
operating = not remaining and not carried and bool(stops)
if operating:
    window = 'operations'
    start, end = day(I.CARRIED_TO) + dt.timedelta(days=1), stops[-1]
days_left = (end - clock).days
per_activity = days_left / remaining if remaining else 0

# Where the clock should stand if work has kept the pace set at the last re-baseline.
base = clock_rec.get('baseline')
on_pace = (day(base['date']) + dt.timedelta(days=round((len(done) - base['done']) * base['per_activity']))) if base else clock

overdue = []
cycles = json.load(open(os.path.join(I.STATE, 'recurring.json'), encoding='utf-8'))
for ck, c in cycles.items():
    key, cycle = ck.split('@')
    if day(c['due']) < clock and not os.path.exists(I.EP.record(key, f'{cycle}.md')):
        overdue.append(f"{ck} (due {c['due']}, issue #{c['number']})")


def after(n):
    if operating:
        ahead = [s for s in stops if s > clock]
        if not ahead:
            sys.exit(f'the clock stands at the last operations stop, {stops[-1]}')
        return ahead[0]
    return clock + dt.timedelta(days=max(1, round(n * per_activity)))


if len(sys.argv) > 1 and sys.argv[1] == 'baseline':
    clock_rec['baseline'] = {'date': clock.isoformat(), 'done': len(done), 'per_activity': round(per_activity, 2)}
    open(CLOCK, 'w', encoding='utf-8', newline='\n').write(json.dumps(clock_rec, indent=1) + '\n')
    print(f"baseline {clock_rec['baseline']}")
    sys.exit(0)

if len(sys.argv) > 2 and sys.argv[1] == 'next':
    print(after(int(sys.argv[2])).isoformat())
    sys.exit(0)

print(f'{window[0].upper()}{window[1:]}, {start} to {end}. Clock {clock}.')
if operating:
    print(f'Every activity through Phase {phase} is Done. Operations stops: ' + ', '.join(f'{d} ({w})' for d, w in I.OPERATIONS) + '.')
else:
    print(f'{len(done)} of {len(planned)} activities Done, {remaining} remaining in {days_left} days: '
          f'{per_activity:.2f} days per activity.')
    print(f'At the baseline pace, the clock should stand at {on_pace} for the work Done.' if base else 'No baseline recorded.')
print('Cycles past due without a record: ' + (', '.join(overdue) if overdue else 'none'))

if '--check' in sys.argv:
    problems = []
    if remaining and clock > end:
        problems.append(f'the clock is past {window} with {remaining} activities remaining')
    if operating and clock not in stops and clock != day(I.CARRIED_TO):
        problems.append(f'the clock stands at {clock}, which is not an operations stop')
    if operating and clock > stops[-1]:
        problems.append(f'the clock is past the last operations stop, {stops[-1]}')
    if not operating and (clock - on_pace).days > 7:
        problems.append(f'the clock is {(clock - on_pace).days} days ahead of the baseline pace for the work Done')
    if overdue:
        problems.append('cycles past due without their records')
    if problems:
        sys.exit('; '.join(problems))
