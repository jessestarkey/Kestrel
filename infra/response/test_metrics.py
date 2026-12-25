"""Prove metrics.py measures each incident as metrics.yaml says, and check_metrics.py
rejects metrics that drift from IRP Section 7 or the dashboard. RS-2.5.4.

The incident cases use fixed times in 2099, so none depends on the clock. Each check case
copies a file into a temporary folder outside the repository and edits the copy.
Run from the repository root: python infra/response/test_metrics.py
"""
import datetime as dt, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_metrics as C  # noqa: E402
import metrics as M  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


NOW = dt.datetime(2099, 3, 1, 12, 0, tzinfo=dt.timezone.utc)
closed = {'key': 'INC-2099-0001', 'severity': 2, 'activity_started': '2099-02-01T00:00:00Z', 'discovered': '2099-02-01T02:00:00Z',
          'opened': '2099-02-01T02:01:00Z', 'declared': '2099-02-01T02:20:00Z', 'contained': '2099-02-01T05:20:00Z',
          'recovered': '2099-02-02T05:20:00Z', 'closed': '2099-02-03T00:00:00Z',
          'reports': {'CSSP': '2099-02-01T02:20:00Z', 'AO': '2099-02-01T07:00:00Z'}}
r = M.build(closed, '2099-02-01T02:40:00Z', NOW)
expect('each mean time runs between its two moments', (r['mttd_minutes'], r['mttt_minutes'], r['mttc_minutes'], r['mttr_minutes']) == (120.0, 20.0, 180.0, 1440.0))
expect('a severity 2 page acknowledged in 20 minutes is within its 30', r['ack_within'] is True and r['ack_minutes'] == 20.0)
ao = next(x for x in r['reports'] if x['obligation'] == 'AO')
expect('an AO report made 5 hours after discovery misses its 4 hour deadline', ao['within'] is False)
expect('the CSSP report at declaration is within its deadline', next(x for x in r['reports'] if x['obligation'] == 'CSSP')['within'] is True)
expect('a closed incident has no age', r['state'] == 'closed' and r['age_hours'] is None)

late = dict(closed, key='INC-2099-0002', severity=1, contained=None, recovered=None, closed=None, reports={})
r = M.build(late, None, NOW)
expect('an open incident counts its age and leaves later moments empty', r['state'] == 'open' and r['age_hours'] > 0 and r['mttc_minutes'] is None)
expect('an unacknowledged page past its window is outside it', r['ack_within'] is False)
r = M.build(dict(late, severity=4), None, NOW)
expect('a severity that pages no one is not measured for acknowledgment', r['ack_within'] is None)
expect('an exercise record is left out', M.build(dict(closed, labels=['exercise']), None, NOW) is None)

IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
DASH = os.path.join(ROOT, 'infra', 'splunk', 'dashboards', 'incident-response-metrics.yaml')
expect('the committed metrics pass', C.check() == [])
d = tempfile.mkdtemp()
try:
    def broken(kind, edit):
        cfg = yaml.safe_load(open(os.path.join(HERE, 'metrics.yaml'), encoding='utf-8'))
        dash = yaml.safe_load(open(DASH, encoding='utf-8'))
        irp = open(IRP, encoding='utf-8').read()
        if kind == 'cfg':
            edit(cfg)
        elif kind == 'dash':
            edit(dash)
        else:
            irp = edit(irp)
        paths = [os.path.join(d, n) for n in ('m.yaml', 'irp.md', 'dash.yaml')]
        yaml.safe_dump(cfg, open(paths[0], 'w', encoding='utf-8'), sort_keys=False)
        open(paths[1], 'w', encoding='utf-8').write(irp)
        yaml.safe_dump(dash, open(paths[2], 'w', encoding='utf-8'), sort_keys=False)
        return C.check(*paths)

    expect('a metric renamed away from the IRP is refused', broken('cfg', lambda c: c['metrics'][0].update(name='Time to notice')))
    expect('a metric measuring something the IRP does not say is refused', broken('irp', lambda t: t.replace('| From the alert to declaration or closure |', '| From the alert to the page |')))
    expect('a metric timed from a moment the record lacks is refused', broken('cfg', lambda c: c['metrics'][2].update({'from': 'paged'})))
    expect('a timed obligation with no report field is refused', broken('cfg', lambda c: c['metrics'][-1]['report_fields'].pop('DC3')))
    expect('a dashboard missing a metric is refused', broken('dash', lambda x: x['rows'].pop(2)))
    expect('a panel reading alerts instead of incidents is refused', broken('dash', lambda x: x['rows'][0][0].update(search='`notable` | stats count BY severity mttd_minutes')))
    expect('counting exercises in live measures is refused', broken('cfg', lambda c: c.update(left_out=[])))
finally:
    shutil.rmtree(d, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('metrics.py and check_metrics.py hold every case')
