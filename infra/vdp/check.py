"""Check KESTREL's vulnerability disclosure program. AP-5.10.1 to AP-5.10.3.

The rules:
  (1) Scope. The hosts in scope are exactly the names in the public zone, and the program
      names its operator, policy, and who confirmed scope. Denial of service, social
      engineering, and physical testing are never allowed.
  (2) security.txt follows RFC 9116: one Contact or more, exactly one Expires in RFC 3339
      form, later than the demo clock and less than a year past it, a Policy that is the
      program's, and a Canonical URL at the well-known path for every host in scope.
      If the file is not yet served, the record says why, who serves it, and when, after
      the clock.
  (3) Intake and triage. A relayed report lands in a named queue with an owner, is
      validated within a stated number of business days, is rated on the VPMP's tiers,
      and gets one of the listed dispositions.
  (4) Reports. Each was validated within the triage window, carries a disposition from
      the list and the written disposition sent back, and a confirmed report carries its
      VPMP tier, its remediation ticket, an agreed disclosure date or the researcher's
      decision, and whether the researcher takes credit.

Run from the repository root: python infra/vdp/check.py [program] [security.txt]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
P = yaml.safe_load(open(args[0] or os.path.join(HERE, 'program.yaml'), encoding='utf-8'))
TXT = open(args[1] or os.path.join(HERE, 'security.txt'), encoding='utf-8').read()
DNS = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'dns.yaml'), encoding='utf-8'))
TIERS = set(yaml.safe_load(open(os.path.join(ROOT, 'infra', 'vpmp', 'tiers.yaml'), encoding='utf-8'))['tiers'])
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []


def business_days(a, b):
    """Business days from a to b, not counting a."""
    n, d = 0, a
    while d < b:
        d += datetime.timedelta(days=1)
        n += d.weekday() < 5
    return n


# (1) Scope.
prog, scope = P.get('program') or {}, P.get('scope') or {}
public = sorted(r['name'] for r in DNS['public_zone']['records'])
if sorted(scope.get('hosts') or []) != public:
    errors.append(f"the hosts in scope must be the public zone's names, {public}")
for f in ('operator', 'policy_url', 'scope_confirmed_by', 'enrollment'):
    if not prog.get(f):
        errors.append(f'the program names no {f}')
for never in ('Denial of service', 'Social engineering', 'Physical testing'):
    if never not in (P.get('never_allowed') or []):
        errors.append(f'{never} must never be allowed')

# (2) security.txt.
fields = {}
for line in TXT.splitlines():
    if line.strip() and not line.startswith('#'):
        k, _, v = line.partition(':')
        fields.setdefault(k.strip().lower(), []).append(v.strip())
if not fields.get('contact'):
    errors.append('security.txt needs a Contact')
exp = fields.get('expires', [])
if len(exp) != 1:
    errors.append('security.txt needs exactly one Expires')
else:
    try:
        when = datetime.datetime.fromisoformat(exp[0].replace('Z', '+00:00')).date()
        if not CLOCK < when <= CLOCK + datetime.timedelta(days=365):
            errors.append(f'security.txt expires {when}, which must fall after the clock, {CLOCK}, and less than a year past it')
    except ValueError:
        errors.append(f'security.txt Expires {exp[0]!r} is not an RFC 3339 date and time')
if prog.get('policy_url') not in fields.get('policy', []):
    errors.append("security.txt's Policy must be the program's policy")
for h in scope.get('hosts') or []:
    if f'https://{h}/.well-known/security.txt' not in fields.get('canonical', []):
        errors.append(f'security.txt names no Canonical URL for {h}')
st = P.get('security_txt') or {}
if st.get('served') != 'served':
    due = st.get('due')
    if not (st.get('reason') and st.get('owner') and isinstance(due, datetime.date) and due > CLOCK):
        errors.append('security.txt is not served, so the record needs a reason, an owner, and a due date after the clock')

# (3) Intake and triage.
intake, tri = P.get('intake') or {}, P.get('triage') or {}
if not intake.get('queue') or not intake.get('owner') or not intake.get('monitored_by'):
    errors.append('a relayed report must land in a named, owned, monitored queue')
window = tri.get('validate_within_business_days') or 0
if not 0 < window <= 5:
    errors.append('the Security Team must validate a relayed report within a stated number of business days, at most 5')
if tri.get('severity_scale') != 'VPMP':
    errors.append("reports are rated on the VPMP's tiers, like every other finding")
DISP = set(tri.get('dispositions') or [])
if 'confirmed' not in DISP or 'duplicate' not in DISP:
    errors.append('the dispositions must include confirmed and duplicate')
dis = P.get('disclosure') or {}
if dis.get('date_agreed_at') != 'triage' or not 0 < (dis.get('update_every_days') or 0) <= 30 or not dis.get('credit'):
    errors.append('the disclosure date is agreed at triage, DC3 is updated at least every 30 days, and credit is offered')

# (4) Reports.
seen = set()
for r in P.get('reports') or []:
    rid = r.get('id', '?')
    if rid in seen:
        errors.append(f'{rid}: two reports share the id')
    seen.add(rid)
    if r.get('host') not in (scope.get('hosts') or []) and r.get('disposition') != 'out-of-scope':
        errors.append(f"{rid}: names {r.get('host')}, which is out of scope, so it must be dispositioned out-of-scope")
    rel, val = r.get('relayed'), r.get('validated')
    if not isinstance(rel, datetime.date) or not isinstance(val, datetime.date) or val < rel:
        errors.append(f'{rid}: needs its relayed and validated dates')
    elif business_days(rel, val) > window:
        errors.append(f'{rid}: was validated {business_days(rel, val)} business days after relay, past the {window}-day window')
    if r.get('disposition') not in DISP:
        errors.append(f"{rid}: its disposition {r.get('disposition')!r} is not one the program lists")
    if not r.get('written_disposition'):
        errors.append(f'{rid}: every report gets a written disposition, duplicates and rejections included')
    if r.get('disposition') == 'confirmed':
        if r.get('tier') not in TIERS:
            errors.append(f"{rid}: a confirmed report carries a VPMP tier, not {r.get('tier')!r}")
        if not r.get('ticket'):
            errors.append(f'{rid}: a confirmed report carries its remediation ticket')
        dd = r.get('disclosure_date')
        if not (isinstance(dd, datetime.date) or dd == 'researcher-declined'):
            errors.append(f'{rid}: a confirmed report carries its agreed disclosure date, or the researcher declining one')
        if r.get('credit') not in ('credited', 'declined'):
            errors.append(f'{rid}: a confirmed report records whether the researcher takes credit')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(scope['hosts'])} hosts in the DoD program's scope, security.txt valid until {exp[0]}, {len(P.get('reports') or [])} reports")
