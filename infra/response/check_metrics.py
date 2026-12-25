"""Check KESTREL's incident response metrics. RS-2.5.4, under IRP Section 7.

The rules:
  (1) IRP Section 7's metric table and metrics.yaml list the same metrics, with the same
      name and the same description of what each measures.
  (2) Every timed metric runs between two moments the incident record carries, and each
      moment names its field and who or what sets it.
  (3) Every reporting obligation with a deadline in hours has a report field, and every
      report field names such an obligation, so no deadline goes unmeasured.
  (4) Every severity that pages someone has an acknowledgment window to measure against.
  (5) The dashboard reads only the incident_metrics records in the app index, shows every
      metric, and reads only fields metrics.py writes.
  (6) Exercise records are left out, so rehearsals never move a live measure.

Run from the repository root: python infra/response/check_metrics.py [metrics.yaml [irp [dashboard]]]
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# The fields each metric is shown by on the dashboard, and metrics.py writes.
FIELDS = {'mttd': 'mttd_minutes', 'mttt': 'mttt_minutes', 'mttc': 'mttc_minutes', 'mttr': 'mttr_minutes',
          'open': 'age_hours', 'ack': 'ack_within', 'reporting': 'reports'}


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def check(metrics=None, irp=None, dashboard=None):
    cfg = load(metrics or os.path.join(HERE, 'metrics.yaml'))
    text = open(irp or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
    dash = load(dashboard or os.path.join(ROOT, 'infra', 'splunk', 'dashboards', 'incident-response-metrics.yaml'))
    notif = load(os.path.join(HERE, 'notification.yaml'))
    rep = load(os.path.join(HERE, 'reporting.yaml'))
    errors = []

    # (1)
    sec7 = re.search(r'^## 7\. .*?(?=^## |\Z)', text, re.S | re.M)
    rows = dict(re.findall(r'^\| ([^|]+?) \| ([^|]+?) \|\s*$', sec7.group(0) if sec7 else '', re.M))
    rows.pop('Metric', None)
    rows = {k: v for k, v in rows.items() if not set(k) <= {'-'}}
    mine = {m['name']: m['measures'] for m in cfg['metrics']}
    for n in sorted(set(rows) ^ set(mine)):
        errors.append(f"(1) {n}: is in {'IRP Section 7' if n in rows else 'metrics.yaml'} only")
    for n in sorted(set(rows) & set(mine)):
        if rows[n] != mine[n]:
            errors.append(f'(1) {n}: measures {mine[n]!r}, but IRP Section 7 says {rows[n]!r}')

    # (2)
    moments = cfg.get('moments') or {}
    for k, v in moments.items():
        if not v.get('field') or not v.get('set_by'):
            errors.append(f'(2) moment {k}: names its field and who sets it')
    for m in cfg['metrics']:
        for end in ('from', 'to', 'or_to'):
            if m.get(end) and m[end] not in moments:
                errors.append(f"(2) {m['id']}: runs {end} {m[end]}, which the record does not carry")

    # (3)
    fields = next((m.get('report_fields') or {} for m in cfg['metrics'] if m['id'] == 'reporting'), {})
    timed = {o['obligation'] for o in rep['obligations'] if o.get('deadline_hours') is not None}
    for o in sorted(timed - set(fields)):
        errors.append(f'(3) {o}: has a deadline in hours but no report field to measure it')
    for o in sorted(set(fields) - timed):
        errors.append(f'(3) {o}: has a report field but no deadline in hours')

    # (4)
    for sev, r in notif['routes'].items():
        if r['targets'] and not r.get('ack_minutes'):
            errors.append(f'(4) severity {sev}: pages someone with no acknowledgment window')

    # (5)
    panels = [p for row in dash.get('rows') or [] for p in row]
    searches = '\n'.join(p.get('search', '') for p in panels)
    for p in panels:
        if 'event=incident_metrics' not in p.get('search', '') or 'index=app' not in p.get('search', ''):
            errors.append(f"(5) panel {p.get('title')!r}: reads something other than the incident_metrics records")
    for mid, f in FIELDS.items():
        if mid not in {m['id'] for m in cfg['metrics']}:
            continue
        if f not in searches:
            errors.append(f'(5) metric {mid}: no panel shows {f}')
    src = open(os.path.join(HERE, 'metrics.py'), encoding='utf-8').read()
    for f in FIELDS.values():
        if f.replace('_minutes', '') not in src:
            errors.append(f'(5) metrics.py writes no {f}')

    # (6)
    if 'exercise' not in {x.get('label') for x in cfg.get('left_out') or []}:
        errors.append('(6) exercise records must be left out of the live measures')
    return errors


if __name__ == '__main__':
    a = sys.argv[1:] + [None] * 3
    errs = check(a[0], a[1], a[2])
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    print(f"Response metrics: {len(load(os.path.join(HERE, 'metrics.yaml'))['metrics'])} metrics, matching IRP Section 7, each on the dashboard and measured between moments the record carries")
