"""Decide each step of a fleet maintenance window. ID-4.5.2, ID-4.5.3, ID-4.5.5, and
ID-4.5.6, under AMP Section 10 and maintenance-windows.yaml.

ot-maintenance-window.yml passes the window's change record, its access requests, and the
maintainer group's members, and acts on what this prints. Four phases:
  open    whether the window may open, and which maintainers join the group. It opens
          only (1) inside the schedule, (2) on an approved change record, (3) with the
          shift lead's airborne check recorded, and a maintainer joins only with (4) an
          approved request for this window and site, decided by someone else, (5) a
          passed inspection of every tool on it, and (6) for a vendor, an open Vendor
          Support Access request.
  close   who leaves the group. At the window's end everyone does, unless an extension
          is granted, and the hourly sweep removes anyone left outside a window.
  extend  whether an extension is granted, which needs both approvers, distinct people,
          within the extension schedule, once per window.
  review  the deviations in a filed window record.
Missing data refuses the step, since access that cannot be tied to an approval is not given.

Usage: python maintenance_window.py <open|close|extend|review> input.(json|yaml)
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'maintenance-windows.yaml'), encoding='utf-8'))
ZONES = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'ot-zones.yaml'), encoding='utf-8'))
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def when(text):
    t = dt.datetime.fromisoformat(str(text).replace('Z', '+00:00'))
    return t.astimezone(dt.timezone.utc).replace(tzinfo=None) if t.tzinfo else t


def spans(schedule, day=None):
    """[(start, end)] of a weekly schedule on a date, as naive UTC datetimes."""
    out = []
    for d, ranges in ZONES['schedules'][schedule]['weekly'].items():
        if day is not None and DAYS.index(d.lower()) == day.weekday():
            for r in ranges:
                a, b = r.split('-')
                out.append((dt.datetime.combine(day, dt.time.fromisoformat(a)), dt.datetime.combine(day, dt.time.fromisoformat(b))))
    return out


def inside(t, schedule):
    return any(a <= t < b for a, b in spans(schedule, t.date()))


def from_jira(issue, fields):
    """A Fleet Maintenance Access request as Jira's REST API returns it, reduced to the
    fields open_window reads. A request already in that form is returned unchanged."""
    if 'fields' not in (issue or {}):
        return issue
    f = issue['fields'] or {}
    val = lambda k: (f.get(fields[k]) or {}).get('value') if isinstance(f.get(fields[k]), dict) else f.get(fields[k])
    names = lambda k: [x.get('value', x) if isinstance(x, dict) else x for x in f.get(fields[k]) or []]
    return {'id': issue.get('key'), 'status': (f.get('status') or {}).get('name'), 'window': val('window'),
            'site': val('site'), 'change': val('change'), 'maintainer': (f.get(fields['maintainer']) or {}).get('name'),
            'devices': names('devices'), 'tools': names('tools'), 'vendor': bool(val('vendor_case')),
            'approver': (f.get(fields['approver']) or {}).get('name'),
            'inspections': [{'maintainer': (f.get(fields['maintainer']) or {}).get('name'), 'tool': t, 'result': 'passed'}
                            for t in names('inspections')]}


def open_window(data):
    now = when(data['now'])
    reasons, add = [], []
    if not inside(now, REG['schedule']['firewall_schedule']):
        reasons.append('the time is outside the maintenance window')
    change = data.get('change') or {}
    if change.get('status') != 'Approved':
        reasons.append('the change record is not approved')
    if not truth(change.get('airborne_check')):
        reasons.append('the shift lead has not recorded that no aircraft is airborne')
    if reasons:
        return {'open': False, 'reasons': reasons, 'add': []}
    fields = REG['request']['jira_fields']
    requests = [from_jira(r, fields) for r in data.get('requests') or []]
    found = list(data.get('inspections') or []) + [i for r in requests for i in r.get('inspections') or []]
    inspected = {(i.get('maintainer'), i.get('tool')) for i in found if i.get('result') == 'passed'}
    vendors = {v.get('engineer') for v in data.get('vendor_requests') or [] if v.get('status') == 'open'}
    refused = []
    for r in requests:
        who, why = r.get('maintainer'), None
        if r.get('status') != 'Approved' or not r.get('approver'):
            why = 'its request is not approved'
        elif r.get('approver') == who and not REG['request']['self_approval']:
            why = 'it approved its own request'
        elif r.get('window') != now.date().isoformat() or r.get('site') != data.get('site') or r.get('change') != change.get('id'):
            why = 'its request is for another window, site, or change'
        elif any((who, t) not in inspected for t in r.get('tools') or []):
            why = 'a tool on its request has no passed inspection'
        elif r.get('vendor') and who not in vendors:
            why = 'a vendor engineer needs an open Vendor Support Access request'
        if why:
            refused.append({'maintainer': who, 'reason': why})
        elif who not in add:
            add.append(who)
    return {'open': True, 'reasons': [], 'add': add, 'refused': refused}


def truth(v):
    """A flag that may arrive as a boolean or as the string Ansible renders it to."""
    return v is True or str(v).strip().lower() == 'true'


def close_window(data):
    """Who leaves the group. The hourly sweep keeps the members inside an open window, and
    any run keeps them inside a granted extension. Everyone else leaves."""
    now = when(data['now'])
    granted = truth((data.get('overrun') or {}).get('granted'))
    keep = (truth(data.get('sweep')) and inside(now, REG['schedule']['firewall_schedule'])) or (
        granted and inside(now, REG['extension']['schedule']))
    members = list(data.get('members') or [])
    return {'remove': [] if keep else members, 'end_sessions': not keep}


def extend_window(data):
    e, reasons = data.get('overrun') or {}, []
    by = {a.get('role'): a.get('by') for a in e.get('approvals') or [] if a.get('by')}
    if set(by) != set(REG['extension']['approvers']):
        reasons.append(f"it needs both approvers: {REG['extension']['approvers']}")
    elif len(set(by.values())) < len(by):
        reasons.append('the two approvals must come from two people')
    if (e.get('minutes') or 0) > REG['extension']['max_minutes'] or (e.get('minutes') or 0) <= 0:
        reasons.append(f"an extension lasts at most {REG['extension']['max_minutes']} minutes")
    if (data.get('earlier_extensions') or 0) >= REG['extension']['per_window']:
        reasons.append('this window has had its extension')
    if data.get('requested') and data.get('window_end') and when(data['requested']) >= when(data['window_end']):
        reasons.append('an extension is approved before the window ends')
    return {'granted': not reasons, 'reasons': reasons, 'extended_sites': [data.get('site')] if not reasons else []}


def minutes(hhmm):
    h, m = str(hhmm).split(':')
    return int(h) * 60 + int(m)


def review(rec):
    """The deviations in a window record, as plain sentences. Times are HH:MM in UTC on the
    window's date, so a record awaiting its date can still be reviewed."""
    out = []
    approved = {r['maintainer']: set(r.get('devices') or []) for r in rec.get('requests') or [] if r.get('status') == 'Approved'}
    win = rec.get('window') or {}
    try:
        start, end = minutes(win['start']), minutes(win['end'])
    except (KeyError, ValueError):
        return ['the record has no window times to review against']
    ext = rec.get('overrun') or {}
    if ext.get('granted'):
        end += ext.get('minutes') or 0
    for s in rec.get('sessions') or []:
        who, dev = s.get('user'), s.get('device')
        if who not in approved:
            out.append(f'{who} worked without an approved request')
        elif dev not in approved[who]:
            out.append(f'{who} worked on {dev}, which the request does not name')
        try:
            if minutes(s['start']) < start or minutes(s['end']) > end:
                out.append(f'{who} worked outside the window on {dev}')
        except (KeyError, ValueError):
            out.append(f'{who} has a session with no times')
    close = rec.get('close') or {}
    if close.get('group_emptied') is not True:
        out.append('the maintainer group was not emptied at the close')
    changed = set(close.get('credentials_changed') or [])
    for c in rec.get('retrieved') or []:
        if c not in changed:
            out.append(f'retrieved credential {c} was not changed')
    return out


PHASES = {'open': open_window, 'close': close_window, 'extend': extend_window, 'review': review}

if __name__ == '__main__':
    phase, path = sys.argv[1], sys.argv[2]
    text = open(path, encoding='utf-8').read()
    data = yaml.safe_load(text)
    print(json.dumps(PHASES[phase](data), sort_keys=True, default=str))
