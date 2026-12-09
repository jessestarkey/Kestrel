"""Check the service desk's due-date rule against the VPMP. AP-5.12.1.

The rules:
  (1) The rule's days equal VPMP Section 1's infrastructure table, standard and faster
      columns, for every severity, since fielded dependencies follow that clock.
  (2) Every severity Dependency-Track's Jira template can label has a row, and an
      unrated finding takes the shortest deadline.
  (3) The template labels the faster clock with the same tag the release pipeline sets.

Run from the repository root: python infra/jira/check_due_dates.py [repository-root]
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
rule = yaml.safe_load(read('infra', 'jira', 'vpmp-due-dates.yaml'))
vpmp = read('tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md')
template = read('infra', 'kubernetes', 'dependency-track', 'jira-template.peb')
clock = read('infra', 'pipeline', 'scripts', 'vpmp_clock.py')
errors = []

# (1) The VPMP's infrastructure table, the first table after "**Infrastructure.**".
section = vpmp.split('**Infrastructure.**', 1)[-1]
table = {m[0].lower(): {'standard': int(m[1]), 'faster': int(m[2])}
         for m in re.findall(r'^\| (Critical|High|Medium|Low) \| (\d+) days \| (\d+) days \|', section, re.M)}
if len(table) != 4:
    errors.append('the VPMP infrastructure table could not be read')
due = rule.get('due_days') or {}
for sev, want in table.items():
    if due.get(sev) != want:
        errors.append(f'{sev}: the rule sets {due.get(sev)}, the VPMP sets {want}')
for sev in due:
    if sev not in table:
        errors.append(f'{sev}: the VPMP rates no such severity')

# (2) Every label, and unrated findings.
if not re.search(r'"vpmp-\{\{ subject\.vulnerability\.severity \| lower \}\}"', template):
    errors.append('the Jira template does not label each ticket with its severity')
if due and rule.get('unrated') != min(due, key=lambda s: due[s]['faster']):
    errors.append('an unrated finding must take the shortest deadline')
for sev in due:
    if f'vpmp-{sev}' not in rule.get('condition', ''):
        errors.append(f'{sev}: the rule does not trigger on vpmp-{sev}')

# (3) The faster clock's tag.
if "'vpmp-faster'" not in clock or 'contains "vpmp-faster"' not in template or '"vpmp-faster"' not in template:
    errors.append('the template and the release pipeline must both name the faster clock vpmp-faster')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"The service desk's due dates match the VPMP's {len(table)} severities in both clocks")
