"""Check the account hygiene register. ID-1.8.3 and ID-1.8.4, under AMP Section 4.

The rules:
  (1) The dormancy thresholds are the ones AMP Section 4 states, removal comes after
      disabling, and the run guard is the personnel sync's.
  (2) The last sign-in report exists, writes the lookup the register names, and reads
      only indexes the named Splunk sources fill, each of them configured. The register
      adds no source.
  (3) The playbook runs the decider, after the personnel sync's 06:00 run, and never
      changes a Tier 0 account or a duplicate itself.
  (4) The break-glass register names the accounts the decider excludes.
  (5) The duplicate rules are the ones the decider raises.
  (6) Each reconciliation names a known rule, two or more accounts, the date it was found,
      and its issue. A decided one names a known decision, who decided it, and when.
      Each quarter that has ended since the first candidate has a review.

Run from the repository root: python infra/identity/check_hygiene.py [hygiene.yaml]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
text = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'hygiene.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
d = reg['dormancy']

# (1) Thresholds.
amp = text('tools', 'github', 'wiki', 'Account-Management-Plan.md')
m = re.search(r'An account with no sign-in for (\d+) days is disabled, and one dormant for (\d+) days is removed', amp)
if not m or (int(m.group(1)), int(m.group(2))) != (d['disable_days'], d['remove_days']):
    errors.append(f"(1) AMP Section 4 does not state the register's thresholds, {d['disable_days']} and {d['remove_days']} days")
if d['remove_days'] <= d['disable_days']:
    errors.append('(1) removal must come after disabling')
sync = load('infra', 'identity', 'enrollment.yaml')['sync']
if (d['halt_share'], d['halt_minimum']) != (sync['halt_share'], sync['halt_minimum']):
    errors.append("(1) the run guard differs from the personnel sync's")

# (2) The report and its sources.
reports = [r for p in ('infra/splunk/reports',) for f in sorted(os.listdir(os.path.join(ROOT, p))) if f.endswith('.yaml')
           for r in load(p, f)['reports']]
rep = next((r for r in reports if r['name'] == d['last_sign_in']['report']), None)
sources = {s['id']: s for s in load('infra', 'splunk', 'sources.yaml')['sources']}
if not rep:
    errors.append(f"(2) no Splunk report named {d['last_sign_in']['report']}")
else:
    if f"outputlookup {d['last_sign_in']['lookup']}" not in rep['search']:
        errors.append(f"(2) the report does not write {d['last_sign_in']['lookup']}")
    named = [sources.get(s) for s in d['last_sign_in']['sources']]
    if None in named or any(s['status'] != 'configured' for s in named):
        errors.append('(2) every source the report reads is a configured source in sources.yaml')
    else:
        allowed = {s['index'] for s in named}
        for i in re.findall(r'\bindex=([A-Za-z0-9_]+)', rep['search']):
            if i not in allowed:
                errors.append(f'(2) the report reads index {i}, which the named sources do not fill')
if d['last_sign_in'].get('later') not in sources:
    errors.append('(2) the source station sign-ins will come from is not in sources.yaml')

# (3) The playbook.
play = text('infra', 'ansible', 'account-hygiene.yml')
if 'identity/account_hygiene.py' not in play:
    errors.append('(3) the playbook does not run the decider')
if int(d['schedule'].split()[1]) <= 6:
    errors.append('(3) the job runs before the personnel sync finishes at 06:00')
if 'loop: "{{ hygiene.tier0 }}"' not in play or 'Disable-ADAccount' in play.split('hygiene.tier0')[1]:
    errors.append('(3) a Tier 0 account is opened as a task, never changed')
if re.search(r'hygiene\.duplicates[^\n]*\n(?:.*\n){0,3}.*(Disable|Remove)-AD', play):
    errors.append('(3) a duplicate is raised for reconciliation, never changed')

# (4) Break-glass.
bg = load('infra', 'identity', 'break-glass.yaml')
if d['excluded'] != 'break-glass' or not [a for s in bg['sets'] for a in s.get('accounts') or []]:
    errors.append('(4) the break-glass register names no account to exclude')

# (5) Duplicate rules.
decider = text('infra', 'identity', 'account_hygiene.py')
raised = set(re.findall(r"'rule': '([a-z-]+)'", decider))
rules = {r['id'] for r in reg['duplicates']['rules']}
if raised != rules:
    errors.append(f'(5) the register defines {sorted(rules)}, the decider raises {sorted(raised)}')

# (6) Reconciliations and reviews.
decisions = set(reg['duplicates']['decisions'])


def quarter(day):
    return f'{day.year}-Q{(day.month - 1) // 3 + 1}'


found = []
for r in reg.get('reconciliations') or []:
    rid = r.get('id', '?')
    if not re.fullmatch(r'REC-\d{4}-\d{3}', str(rid)):
        errors.append(f'(6) {rid}: an id looks like REC-YYYY-NNN')
    if r.get('rule') not in rules:
        errors.append(f"(6) {rid}: rule {r.get('rule')} is not a duplicate rule")
    if len(r.get('accounts') or []) < 2 or not r.get('issue'):
        errors.append(f'(6) {rid}: names two or more accounts and its issue')
    try:
        f = dt.date.fromisoformat(str(r.get('found')))
        found.append(f)
        if f > clock:
            errors.append(f'(6) {rid}: found after today')
    except ValueError:
        errors.append(f'(6) {rid}: the date it was found is not a date')
    if r.get('decision') and (r['decision'] not in decisions or not r.get('decided_by') or not r.get('closed')):
        errors.append(f'(6) {rid}: a decision is one of {sorted(decisions)}, with who decided it and when')
reviewed = {str(v.get('quarter')) for v in reg.get('reviews') or []}
if found:
    q = min(found)
    q = dt.date(q.year, 3 * ((q.month - 1) // 3) + 1, 1)
    while quarter(q) != quarter(clock):
        if quarter(q) not in reviewed:
            errors.append(f'(6) quarter {quarter(q)} has ended with no review of the candidates')
        q = dt.date(q.year + (q.month + 2) // 12, (q.month + 2) % 12 + 1, 1)

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_n = sum(1 for r in reg.get('reconciliations') or [] if not r.get('decision'))
print(f"Dormancy disables at {d['disable_days']} days and removes at {d['remove_days']}, from the {d['last_sign_in']['report']} report, "
      f"{len(rules)} duplicate rules, and {open_n} of {len(reg.get('reconciliations') or [])} candidates open")
