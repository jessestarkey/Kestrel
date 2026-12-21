"""Build the page for a declared incident, and choose the route its severity selects.
RS-1.5.1, RS-1.5.2, and RS-2.5.3, under IRP Section 2.

Splunk SOAR's notify step calls build() with the incident record and posts the result to
the paging service over F29. A page carries only the incident's ID and its severity, under
KC-90 in the paging service's contract, so build() copies nothing else from the record.
When the service desk could not open the record, SOAR passes its own container ID, and
the page goes out at once under that provisional ID.

route() answers who is paged now and who is reached next, from notification.yaml, so the
same table drives the paging service's configuration and the IRP.

Run: python infra/response/page.py record.json [notification.yaml]
It prints the page and its route as JSON, or exits 2 when the severity pages no one.
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'notification.yaml'), encoding='utf-8'))


def build(record, cfg):
    """The page for a record: its ID and severity, and keys built from those two alone."""
    incident = record.get('key')
    if not incident:
        container = record.get('soar_container')
        if not container:
            raise ValueError('a page needs the record key or, while the service desk is down, the SOAR container ID')
        incident = f"{cfg['page']['provisional_prefix']}{container}"
    if not (re.fullmatch(cfg['page']['incident_pattern'], str(incident)) or re.fullmatch(cfg['page']['provisional_prefix'] + r'\d+', str(incident))):
        raise ValueError(f'{incident!r} is not an incident ID a page may carry')
    severity = record.get('severity')
    if severity not in cfg['routes']:
        raise ValueError(f'severity {severity!r} has no route')
    if not cfg['routes'][severity]['targets']:
        return None
    p = cfg['page']
    page = {'incident': incident, 'severity': severity,
            'routing_key': p['routing_key'].format(severity=severity),
            'dedup_key': p['dedup_key'].format(incident=incident),
            'summary': p['summary'].format(incident=incident, severity=severity)}
    extra = set(page) - set(p['fields']) - {'summary'}
    if extra:
        raise ValueError(f'a page may not carry {sorted(extra)}')
    return page


def route(record, cfg, business_hours=True):
    """Who is paged at once, and each later step, for the record's severity and team."""
    r = cfg['routes'][record['severity']]
    if r['hours'] == 'none' or (r['hours'] == 'business' and not business_hours):
        return {'page_now': [], 'queue': r.get('queue') or 'security-team-triage', 'then': []}
    now = []
    for t in r['targets']:
        if t == 'team-leads':
            lead = cfg['rotations']['team-leads'].get(record.get('team'))
            # An unknown team pages the ISSM in its place, since enrichment opens an
            # inventory defect for the missing owner.
            now.append(lead or cfg['rotations']['team-leads']['Security Team'])
        else:
            now.append(t)
    return {'page_now': now, 'ack_minutes': r['ack_minutes'], 'then': r.get('then') or []}


if __name__ == '__main__':
    args = sys.argv[1:] + [None]
    if not args[0]:
        sys.exit(__doc__)
    cfg = load(args[1])
    rec = json.load(open(args[0], encoding='utf-8'))
    pg = build(rec, cfg)
    if pg is None:
        print(json.dumps({'page': None, 'route': route(rec, cfg)}, indent=2))
        sys.exit(2)
    print(json.dumps({'page': pg, 'route': route(rec, cfg)}, indent=2))
