"""Write each letter's filed copy and the charter's register table from register.yaml. GV-1.3.2.

Each letter is written on the Appointment Letter Template to evidence/GV/GV-1/GV-1.3/GV-1.3.2/<id>.md,
standing in for the signed copy. The Governance Program Charter's register table, between
its markers, lists each current holder.

Run from the repository root: python tools/appointments/build.py
With --check, it fails if a committed letter or the table differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md')
OUT = os.path.join(ROOT, 'evidence', 'GV', 'GV-1', 'GV-1.3', 'GV-1.3.2')
START, END = '<!-- appointments:start -->', '<!-- appointments:end -->'
reg = yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))
officials = reg['officials'] | {'ISSM': next(l['holder'] for l in reg['letters'] if l['role'] == 'ISSM' and l['status'] == 'current')}
TITLE = {'program manager': 'KESTREL Program Manager', 'ISSM': 'KESTREL ISSM'}
FULL = {'ISSM': 'Information System Security Manager (ISSM)', 'ISSO': 'Information System Security Officer (ISSO)', 'Privacy officer': 'Privacy Officer'}
# The privacy officer sits in the program office (CO-4.1.2), and the others in the Security Team.
OFFICE = {'Privacy officer': 'KESTREL Program Office'}


def signer(l):
    """The appointing official's name on the day the letter was issued."""
    if l['signed_by'] == 'ISSM':
        return next(m['holder'] for m in reg['letters'] if m['role'] == 'ISSM' and str(m['effective']) <= str(l['issued'])
                    and not (m.get('ended') and str(m['ended']) <= str(l['issued'])))
    return officials[l['signed_by']]


def letter(l):
    status = {'current': 'In force', 'superseded': f"Superseded by {l.get('superseded_by')}", 'terminated': f"Terminated {l.get('ended')}"}[l['status']]
    return '\n'.join([
        f"# {l['id']}: {l['role']} Appointment, {l['holder']}", '',
        '> **Notional system.** KESTREL is fictional, and so are these people. This page stands in for the signed letter, whose scanned copy a live program would file in the evidence repository.', '',
        '| Field | Value |', '|---|---|',
        f"| Letter | {l['id']} |", f"| Status | {status} |", f"| Register | [register.yaml](../../tools/appointments/register.yaml) |", '',
        f"**MEMORANDUM FOR** {l['holder']}, {OFFICE.get(l['role'], 'KESTREL Security Team')}", '',
        f"**SUBJECT:** Appointment as {FULL[l['role']]} for KESTREL", '',
        f"1. **Appointment.** You are appointed as {FULL[l['role']]}, effective {l['effective']}.",
        f"2. **Boundary.** This appointment covers {l['covers'][0].lower() + l['covers'][1:]}, within {reg['boundary'][0].lower() + reg['boundary'][1:]}.",
        f"3. **Authority.** This appointment confers authority for {l['authority'][0].lower() + l['authority'][1:]}. You hold no authority beyond what this letter and the Governance Program Charter grant.",
        f"4. **Responsibilities.** You accept {l['responsibilities'][0].lower() + l['responsibilities'][1:]}.",
        '5. **Duration.** This appointment remains in force until it is reissued or terminated. It is reissued within 10 business days of a change to your position, the boundary, or the authority, and it ends on your last day in the role.', '',
        f"Signed, {signer(l)}, {TITLE[l['signed_by']]}, {l['issued']}", '',
        '**ACKNOWLEDGMENT.** I accept this appointment and its responsibilities.', '',
        f"Signed, {l['holder']}, {l['accepted']}", '',
    ] + ([f"*{l['note']}*", ''] if l.get('note') else []))


rows = ['| Role | Holder | Covers | Letter dated |', '|---|---|---|---|']
for l in reg['letters']:
    if l['status'] == 'current':
        rows.append(f"| {l['role']} | {l['holder']} | {l['covers'].split(',')[0]} | [{l['id']}](https://github.com/jessestarkey/Kestrel/blob/main/evidence/GV/GV-1/GV-1.3/GV-1.3.2/{l['id']}.md), {l['issued']} |")
charter = open(CHARTER, encoding='utf-8').read()
new_charter = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: START + '\n' + '\n'.join(rows) + '\n' + END, charter, flags=re.S)
outputs = {os.path.join(OUT, f"{l['id']}.md"): letter(l) for l in reg['letters']}

if '--check' in sys.argv:
    stale = [p for p, text in outputs.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != text]
    if new_charter != charter or START not in charter:
        stale.append(CHARTER)
    if stale:
        sys.exit('Out of date with register.yaml, run python tools/appointments/build.py:\n' + '\n'.join(os.path.relpath(p, ROOT) for p in stale))
    print(f'{len(outputs)} filed letters and the charter\'s register table match register.yaml')
else:
    os.makedirs(OUT, exist_ok=True)
    for p, text in outputs.items():
        open(p, 'w', encoding='utf-8', newline='\n').write(text)
    open(CHARTER, 'w', encoding='utf-8', newline='\n').write(new_charter)
    print(f'Wrote {len(outputs)} letters and the charter\'s register table')
