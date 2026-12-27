"""Check the appointment register against the Governance Program Charter. GV-1.3.1 to GV-1.3.3.

The rules, from the GV-1.3 design and the charter's Section 2:
  (1) Every role the charter says is appointed by letter has a current holder, and the
      ISSM has exactly one.
  (2) Every letter carries each field the Appointment Letter Template requires, and is
      signed by the official the charter names for that role. An ISSO's letter is signed
      by the ISSM whose own letter was in force that day.
  (3) Each letter was issued, then accepted by its holder, then took effect, all on or
      before the demo clock.
  (4) A letter that changes is superseded by a new one issued within 10 business days of
      the change, and a departing holder's letter ends on their last day.
  (5) Each letter's signed copy is filed with the GV-1.3.2 evidence.

Run from the repository root: python tools/appointments/check.py [register.yaml [letters-dir]]
"""
import datetime, json, os, re, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'appointments', 'register.yaml')
LETTERS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'evidence', 'GV', 'GV-1', 'GV-1.3', 'GV-1.3.2')
reg = yaml.safe_load(open(REG, encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md'), encoding='utf-8').read()
template = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Appointment-Letter-Template.md'), encoding='utf-8').read()
FIELDS = ('id', 'role', 'holder', 'covers', 'authority', 'responsibilities', 'signed_by', 'issued', 'accepted', 'effective', 'status')
# The roles the charter's table says are appointed by letter, and who appoints each.
appointer = {r: a for r, a in re.findall(r'^\| (ISSM|ISSOs?|Privacy officer) \| [^|]*appointed by the (program manager|ISSM) \|', charter, re.M)}
appointer = {r.rstrip('s'): a for r, a in appointer.items()}
errors = []


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def business_days(a, b):
    return sum(1 for n in range(1, (b - a).days + 1) if (a + datetime.timedelta(days=n)).weekday() < 5)


def in_force(letter, on):
    end = letter.get('ended') or (letter.get('change') or {}).get('date')
    return day(letter['effective']) <= on and (not end or on < day(end))


letters = reg.get('letters') or []
by_id = {l.get('id'): l for l in letters}
if not appointer or 'ISSM' not in appointer:
    errors.append("charter: Section 2's table must say who appoints the ISSM and the ISSOs")
for field in ('person', 'role', 'boundary', 'authority', 'responsibilities', 'effective date', "appointing official's signature", "appointee's signature"):
    if field not in template.lower():
        errors.append(f'template: the Appointment Letter Template must carry the {field}')

for l in letters:
    lid = l.get('id', '?')
    missing = [f for f in FIELDS if not l.get(f)]
    if missing:
        errors.append(f"{lid}: missing {', '.join(missing)}")
        continue
    # (2)
    if l['role'] not in appointer:
        errors.append(f"{lid}: the charter appoints no {l['role']} by letter")
    elif l['signed_by'] != appointer[l['role']]:
        errors.append(f"{lid}: an {l['role']} is appointed by the {appointer[l['role']]}, not the {l['signed_by']}")
    if l['signed_by'] == 'ISSM' and not any(m['role'] == 'ISSM' and in_force(m, day(l['issued'])) for m in letters if m is not l and m.get('effective')):
        errors.append(f"{lid}: no ISSM's letter was in force on {l['issued']} to sign it")
    if l['signed_by'] == 'program manager' and not (reg.get('officials') or {}).get('program manager'):
        errors.append(f'{lid}: the register must name the program manager who signs')
    if 'KESTREL' not in reg.get('boundary', ''):
        errors.append(f'{lid}: the letter must name the KESTREL boundary it covers')
    # (3)
    if not day(l['issued']) <= day(l['accepted']) <= day(l['effective']) <= clock:
        errors.append(f'{lid}: a letter is issued, then accepted, then takes effect, on or before the demo clock')
    # (4)
    if l['status'] == 'superseded':
        ch, new = l.get('change') or {}, by_id.get(l.get('superseded_by'))
        if not ch.get('date') or not ch.get('reason') or not new:
            errors.append(f'{lid}: a superseded letter records the change and the letter that replaced it')
        elif business_days(day(ch['date']), day(new['issued'])) > 10 or day(new['issued']) < day(ch['date']):
            errors.append(f"{lid}: its replacement was issued more than 10 business days after the change on {ch['date']}")
    elif l['status'] == 'terminated':
        if not l.get('ended') or day(l['ended']) != day(l.get('departure', '1900-01-01')):
            errors.append(f"{lid}: a departing holder's letter ends on their last day")
    elif l['status'] != 'current':
        errors.append(f"{lid}: status is current, superseded, or terminated")
    # (5)
    if not os.path.exists(os.path.join(LETTERS, f'{lid}.md')):
        errors.append(f'{lid}: its signed copy is not filed with the GV-1.3.2 evidence')

# (1)
current = [l for l in letters if l.get('status') == 'current']
for role in appointer:
    if not any(l['role'] == role for l in current):
        errors.append(f'{role}: the role has no current holder')
if sum(l['role'] == 'ISSM' for l in current) > 1:
    errors.append('ISSM: only one ISSM letter may be current')
if len({l['holder'] for l in current if l['role'] == 'ISSO'}) != sum(l['role'] == 'ISSO' for l in current):
    errors.append('ISSO: a holder has two current ISSO letters, which should be one letter covering both areas')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Appointments: {len(current)} current letters, {sum(l['role'] == 'ISSO' for l in current)} of them ISSOs, each signed by the official "
      'the charter names, on the template, with its signed copy filed')
