"""Build the site's compliance posture dashboard. CO-1.3.4, under Continuous Monitoring Plan Section 3.

The view puts each control's status beside the age of its evidence, since a control
reported satisfied on old evidence is the row an assessor opens first. It reads the
records themselves on every build, so nobody assembles it before a review:
  controls    every control the SCTM lists, with its designation and implementation
              status, its newest evidence record, that record's age on the demo clock, and
              the state freshness.py gives it: current, stale, or missing
  findings    open findings by source and severity, from the POA&M and the compliance
              finding register. The internal and external audit registers join this table
              when those outcomes are built.
  milestones  each open POA&M item against its next milestone date
  cycle       the next assessment cycle and when the ISSOs' evidence review falls due
It feeds the leadership posture dashboard's compliance panel rather than repeating it.

Usage: python tools/site/compliance_posture.py <out.html>
"""
import collections, datetime as dt, html, json, os, re, subprocess, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import freshness as F  # noqa: E402
import paths as EP  # noqa: E402
from collect import conmon  # noqa: E402
import completeness as Q  # noqa: E402

REPO_URL = 'https://github.com/jessestarkey/Kestrel'
e = html.escape


def sctm():
    """Each control's designation and implementation status, splitting only on unescaped pipes."""
    out = {}
    for line in open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8'):
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)]
        if len(cells) > 5 and re.fullmatch(r'[A-Z]{2}-\d+(\(\d+\))?', cells[1]):
            out[cells[1]] = {'designation': cells[3], 'status': cells[4]}
    return out


def manifest():
    """The evidence records' tags, or None when the evidence check fails."""
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'evidence', 'check.py'), '--manifest'], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def posture(controls, records, cadence, ato, today):
    """One row per control: designation, status, newest record, its age, and its state."""
    states = F.record_state(records, cadence, ato, today)
    rows = []
    for c, info in sorted(controls.items()):
        support = [r for r in states if c in r['controls']]
        newest = max(support, key=lambda r: r['date']) if support else None
        state = 'missing' if not support else 'current' if any(r['state'] == 'current' for r in support) else 'stale'
        if info['designation'] == 'Inherited':
            state = 'inherited'
        elif info['status'] in ('Not applicable', 'Removed'):
            state = 'not applicable'
        rows.append({'control': c, **info, 'state': state, 'newest': newest['date'] if newest else None,
                     'activity': newest['activity'] if newest else None,
                     'age': (today - F._date(newest['date'])).days if newest else None})
    order = {'missing': 0, 'stale': 1, 'current': 2, 'inherited': 3, 'not applicable': 4}
    return sorted(rows, key=lambda r: (order[r['state']], -(r['age'] or 0), r['control']))


def findings():
    """Open findings by source and severity."""
    out = collections.Counter()
    for i in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or []:
        if i['status'] != 'Completed':
            out[(f"POA&M, {i['source']['kind']}", i['severity'])] += 1
    for f in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'compliance', 'findings.yaml'), encoding='utf-8')).get('findings') or []:
        if f.get('disposition') == 'open':
            out[(f"Compliance monitoring, {f['surface']}", f['severity'].capitalize())] += 1
    return out


def milestones(today):
    rows = []
    for i in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or []:
        if i['status'] == 'Completed':
            continue
        nxt = next((m for m in i['milestones'] if not m.get('done')), None)
        due = nxt['due'] if nxt else i['scheduled_completion']
        rows.append({'id': i['id'], 'severity': i['severity'], 'owner': i['owner'], 'status': i['status'],
                     'next': nxt['action'] if nxt else 'Completion', 'due': due, 'days': (due - today).days,
                     'completion': i['scheduled_completion'], 'rebaselines': len(i.get('rebaselines') or [])})
    return sorted(rows, key=lambda r: r['days'])


def link(activity):
    return f'<a href="{REPO_URL}/tree/main/{e(EP.rel(activity))}">{e(activity)}</a>' if activity else ''


def tile(label, value, note, warn):
    return (f'<div class="tile{" warn" if warn else ""}"><div class="label">{e(label)}</div>'
            f'<div class="value">{e(str(value))}</div><div class="note">{e(note)}</div></div>')


def build(out):
    today = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    recs = manifest()
    controls = sctm()
    rows = posture(controls, recs or [], conmon(), F.ato_date(), today)
    count = collections.Counter(r['state'] for r in rows)
    cal, _ = Q.load_calendar()
    nxt = Q.next_cycle(cal, today)
    q = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'evidence', 'quality.yaml'), encoding='utf-8'))
    ms = milestones(today)
    fnd = findings()
    late = sum(1 for m in ms if m['days'] < 0)
    tiles = ''.join([
        tile('Current evidence', count['current'], f"of {len(rows) - count['inherited'] - count['not applicable']} controls KESTREL implements in whole or in part", False),
        tile('Stale evidence', count['stale'], 'Controls whose only records have passed their window', count['stale'] > 0),
        tile('No evidence', count['missing'], 'Controls no record supports yet', count['missing'] > 0),
        tile('Next assessment cycle', nxt['id'] if nxt else 'None', f"Opens {nxt['opens']}, evidence review due {nxt['opens'] - dt.timedelta(days=q['lead_days'])}" if nxt else '', False),
        tile('Open POA&M items', len(ms), f'{late} past a milestone date', late > 0),
        tile('Open findings', sum(fnd.values()), 'From the POA&M and compliance monitoring', False),
    ])
    warn = '' if recs is not None else '<p class="note warn">The evidence check failed on this build, so every control shows as missing until it passes.</p>'
    ctl = '\n'.join(f"<tr class=\"{r['state']}\"><td>{e(r['control'])}</td><td>{e(r['designation'])}</td><td>{e(r['status'])}</td>"
                    f"<td>{e(r['state'])}</td><td>{e(r['newest'] or 'None')}</td><td>{'' if r['age'] is None else r['age']}</td>"
                    f"<td>{link(r['activity'])}</td></tr>" for r in rows)
    sev = ['High', 'Medium', 'Low']
    srcs = sorted({k[0] for k in fnd})
    fnd_rows = '\n'.join(f"<tr><td>{e(s)}</td>" + ''.join(f'<td>{fnd.get((s, v), 0)}</td>' for v in sev) + '</tr>' for s in srcs) \
        or '<tr><td colspan="4">None</td></tr>'
    ms_rows = '\n'.join(f"<tr><td>{e(m['id'])}</td><td>{e(m['severity'])}</td><td>{e(m['status'])}</td><td>{e(m['owner'])}</td><td>{e(m['next'])}</td>"
                        f"<td>{m['due']}</td><td>{m['days']}</td><td>{m['completion']}</td><td>{m['rebaselines']}</td></tr>" for m in ms) \
        or '<tr><td colspan="9">None</td></tr>'
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KESTREL compliance posture</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; margin: 0; color: #1d2433; background: #fbf8f2; }}
header {{ background: #14213d; color: #fff8ec; padding: 24px 16px; }}
header a {{ color: #f2c14e; }}
main {{ max-width: 1100px; margin: 0 auto; padding: 16px; }}
.tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin: 16px 0; }}
.tile {{ border: 1px solid #d9d2c3; border-radius: 6px; padding: 12px; background: #fff; }}
.tile.warn {{ border-left: 4px solid #b5651d; }}
.label {{ font-size: 13px; color: #5a6170; }}
.value {{ font-size: 24px; font-weight: 600; }}
table {{ border-collapse: collapse; width: 100%; margin-bottom: 16px; }}
th, td {{ text-align: left; padding: 6px 8px; border-bottom: 1px solid #d9d2c3; vertical-align: top; }}
tr.missing td:nth-child(4), tr.stale td:nth-child(4) {{ color: #b5651d; font-weight: 600; }}
.note {{ color: #5a6170; font-size: 13px; }}
@media (prefers-color-scheme: dark) {{
  body {{ color: #e8e4da; background: #11151e; }}
  .tile {{ background: #181e2a; border-color: #2c3342; }}
  th, td {{ border-color: #2c3342; }}
  .note, .label {{ color: #a7adb8; }}
  a {{ color: #f2c14e; }}
}}
</style>
</head>
<body>
<header>
<p><a href="../">KESTREL program documents</a></p>
<h1>Compliance posture</h1>
<p>Each control's status beside the age of the evidence behind it, the open findings, and the POA&amp;M against its milestones, as of {today} on the demo clock.</p>
</header>
<main>
<p class="note">Notional system. KESTREL is fictional. This page is generated on every build by <a href="{REPO_URL}/blob/main/tools/site/compliance_posture.py">compliance_posture.py</a> from the SCTM, the evidence records, the assessment calendar, the POA&amp;M, and the compliance finding register. A record stays current for its activity's ConMon period plus a grace period, counted from the later of its date and the ATO decision, as <a href="{REPO_URL}/blob/main/tools/evidence/freshness.py">freshness.py</a> judges it.</p>
{warn}
<div class="tiles">{tiles}</div>
<h2>Controls by evidence state</h2>
<p class="note">Missing controls come first, then stale ones, then the rest by the age of their newest record. Inherited controls are assessed through their provider's package.</p>
<table><thead><tr><th>Control</th><th>Designation</th><th>Implementation status</th><th>Evidence</th><th>Newest record</th><th>Age in days</th><th>Activity</th></tr></thead><tbody>
{ctl}
</tbody></table>
<h2>Open findings by source and severity</h2>
<table><thead><tr><th>Source</th><th>High</th><th>Medium</th><th>Low</th></tr></thead><tbody>
{fnd_rows}
</tbody></table>
<h2>POA&amp;M items against their milestones</h2>
<table><thead><tr><th>Item</th><th>Severity</th><th>Status</th><th>Owner</th><th>Next milestone</th><th>Due</th><th>Days left</th><th>Scheduled completion</th><th>Rebaselines</th></tr></thead><tbody>
{ms_rows}
</tbody></table>
</main>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write(page)
    return count, len(ms)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    count, n = build(sys.argv[1])
    print(f"Compliance posture: {count['current']} controls current, {count['stale']} stale, {count['missing']} missing, {n} open POA&M items")
