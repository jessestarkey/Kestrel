"""Build each incident's response metrics record. RS-2.5.4, under IRP Section 7 and
metrics.yaml.

Each night a Splunk SOAR playbook exports the Security Incidents queue from Jira Service
Management, reads the acknowledgment of each incident's page from the paging service's
incident API over F29, and calls build() with both. It sends each record build() returns
to the HTTP Event Collector as event=incident_metrics in the app index, where the response
metrics dashboard reads the latest record for each incident. A record is rebuilt every
night until its incident closes, so an open incident's age stays current.

Durations are in minutes. A moment the record does not yet carry leaves its metric empty,
never zero, so an incident still open does not pull an average down.

Run: python infra/response/metrics.py EXPORT.json ACKS.json [NOW]
EXPORT.json lists the records, ACKS.json maps each incident key to its first
acknowledgment time, and it prints one JSON line per record.
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reporting  # noqa: E402


def load(name):
    return yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))


def when(v):
    return dt.datetime.fromisoformat(str(v).replace('Z', '+00:00')) if v else None


def minutes(a, b):
    return round((b - a).total_seconds() / 60, 1) if a and b else None


def build(inc, ack, now, cfg=None, notif=None, rep=None):
    """The metrics record for one incident, or None for a record the metrics leave out."""
    cfg, notif, rep = cfg or load('metrics.yaml'), notif or load('notification.yaml'), rep or reporting.load()
    if set(inc.get('labels') or []) & {x['label'] for x in cfg.get('left_out') or []}:
        return None
    t = {k: when(inc.get(k)) for k in cfg['moments']}
    if ack:
        t['acknowledged'] = when(ack)
    m = {x['id']: x for x in cfg['metrics']}
    out = {'event': 'incident_metrics', 'incident': inc['key'], 'severity': inc['severity'], 'state': 'closed' if t['closed'] else 'open'}
    for mid in ('mttd', 'mttc', 'mttr'):
        out[f'{mid}_minutes'] = minutes(t[m[mid]['from']], t[m[mid]['to']])
    out['mttt_minutes'] = minutes(t['discovered'], t['declared'] or t['closed'])
    out['age_hours'] = None if t['closed'] else round((now - t['opened']).total_seconds() / 3600, 1)
    # Acknowledgment against the severity's window. A severity that pages no one is not measured.
    window = notif['routes'][inc['severity']]['ack_minutes']
    taken = minutes(t['declared'], t['acknowledged'])
    if window is None:
        out['ack_within'] = None
    elif taken is None:
        out['ack_within'] = False if t['declared'] and (now - t['declared']).total_seconds() / 60 > window else None
    else:
        out['ack_within'] = taken <= window
    out['ack_minutes'] = taken
    # Each report with a deadline, against the time the record says it was made.
    fields = m['reporting']['report_fields']
    reports = []
    for r in reporting.due(dict(inc, discovered=inc['discovered']), rep):
        due = when(r['due']) if r['due'][:1].isdigit() else None
        if due is None or r['obligation'] not in fields:
            continue
        # A deadline of zero hours means at declaration, as the CSSP's does, since nothing
        # can be reported before the incident exists.
        if due == t['discovered'] and t['declared']:
            due = t['declared']
        made = when((inc.get('reports') or {}).get(r['obligation']))
        within = (made <= due) if made else (False if now > due else None)
        reports.append({'obligation': r['obligation'], 'due': due.isoformat(), 'made': made.isoformat() if made else None, 'within': within})
    out['reports'] = reports
    out['reports_due'] = sum(r['within'] is not None for r in reports)
    out['reports_within'] = sum(r['within'] is True for r in reports)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    export = json.load(open(sys.argv[1], encoding='utf-8'))
    acks = json.load(open(sys.argv[2], encoding='utf-8'))
    now = when(sys.argv[3]) if len(sys.argv) > 3 else dt.datetime.now(dt.timezone.utc)
    for inc in export:
        rec = build(inc, acks.get(inc['key']), now)
        if rec:
            print(json.dumps(rec))
