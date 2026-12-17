"""Publish the month's branch protection compliance report. AP-4.1.3, under ASP Section 5.

The daily scan, branch_protection_scan.py, writes branch-protection-report.json for one
day. This script reads every daily report of a month and writes one report for the PMO
ISSE, in JSON and in Markdown:

  - each repository's status on the month's last scan: conforms, deviates, or under
    exception, with its owning team
  - for each open deviation, the date it began and its age in days, since a percentage
    alone cannot show whether the same repositories keep failing
  - for each repository, how many of the month's scans found it deviating, so a
    repository that drifts and is restored again and again still shows
  - each exception's rules and expiry date
  - the share of repositories conforming on each scanned day, and the days with no scan,
    which are a gap in the evidence rather than a pass

The report is kept for three years as evidence that the protection held across each
assessment period.

Usage:
  branch_protection_monthly.py --month 2028-09 --from-dir DIR        daily reports already downloaded
  branch_protection_monthly.py --month 2028-09 --gitlab PROJECT_ID   read the daily jobs' artifacts with GOVERNANCE_TOKEN
Writes branch-protection-monthly.json and branch-protection-monthly.md.
"""
import argparse, calendar, datetime as dt, glob, json, os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

JOB = 'branch-protection-scan'
ARTIFACT = 'branch-protection-report.json'


def month_days(month):
    y, m = (int(x) for x in month.split('-'))
    return [dt.date(y, m, d) for d in range(1, calendar.monthrange(y, m)[1] + 1)]


def summarize(reports, month):
    """One month's report from its daily reports. Days outside the month are ignored."""
    days = month_days(month)
    by_day = {}
    for r in reports:
        d = dt.date.fromisoformat(r['scanned'])
        if d in days:
            by_day[d] = r  # a rerun on the same day replaces the earlier report
    if not by_day:
        raise ValueError(f'no daily branch protection report falls in {month}')
    scanned = sorted(by_day)
    last = by_day[scanned[-1]]
    deviating_days = {}
    for d in scanned:
        for p in by_day[d]['projects']:
            deviating_days[p['project']] = deviating_days.get(p['project'], 0) + (p['status'] == 'deviates')
    projects = []
    for p in sorted(last['projects'], key=lambda x: x['project']):
        since = p.get('deviating_since') if p['status'] == 'deviates' else None
        projects.append({'project': p['project'], 'team': p.get('team'), 'status': p['status'],
                         'rules': sorted({f['rule'] for f in p.get('findings') or []}),
                         'deviating_since': since,
                         'age_days': (scanned[-1] - dt.date.fromisoformat(since)).days if since else None,
                         'days_deviating': deviating_days.get(p['project'], 0),
                         'exception': p.get('exception')})
    trend = [{'day': d.isoformat(), 'projects': len(by_day[d]['projects']),
              'conforming_pct': round(100 * by_day[d]['counts']['conforms'] / max(len(by_day[d]['projects']), 1), 1)} for d in scanned]
    counts = {s: sum(1 for p in projects if p['status'] == s) for s in ('conforms', 'deviates', 'exception')}
    return {'month': month, 'as_of': scanned[-1].isoformat(), 'standard': last.get('standard'), 'counts': counts,
            'days_scanned': len(scanned), 'days_missing': [d.isoformat() for d in days if d not in by_day and d <= scanned[-1]],
            'oldest_deviation_days': max((p['age_days'] for p in projects if p['age_days'] is not None), default=0),
            'repeat_deviators': [p['project'] for p in projects if p['days_deviating'] and p['status'] != 'deviates'],
            'projects': projects, 'trend': trend}


def markdown(s):
    c = s['counts']
    total = sum(c.values())
    out = [f"# Branch protection compliance, {s['month']}", '',
           f"As of the scan on {s['as_of']}, against standard version {s['standard']}: {c['conforms']} of {total} repositories conform, "
           f"{c['deviates']} deviate, and {c['exception']} operate under an exception. The oldest open deviation is "
           f"{s['oldest_deviation_days']} days old. {s['days_scanned']} daily scans ran this month.", '']
    if s['days_missing']:
        out += [f"No scan ran on {', '.join(s['days_missing'])}. Those days are a gap in the evidence, not a pass.", '']
    out += ['## Open deviations', '', '| Repository | Team | Rules | Deviating since | Age (days) | Days deviating this month |',
            '|---|---|---|---|---|---|']
    dev = sorted((p for p in s['projects'] if p['status'] == 'deviates'), key=lambda p: -p['age_days'])
    out += [f"| {p['project']} | {p['team']} | {', '.join(p['rules'])} | {p['deviating_since']} | {p['age_days']} | {p['days_deviating']} |" for p in dev] \
        or ['| None | | | | | |']
    out += ['', '## Under exception', '', '| Repository | Team | Rules excused | Expires |', '|---|---|---|---|']
    exc = [p for p in s['projects'] if p['status'] == 'exception']
    out += [f"| {p['project']} | {p['team']} | {', '.join(p['exception']['rules'])} | {p['exception']['expires']} |" for p in exc] \
        or ['| None | | | |']
    out += ['', '## Deviated during the month, conforming now', '']
    out += [f"- {p['project']}, on {p['days_deviating']} of {s['days_scanned']} scans" for p in s['projects'] if p['project'] in s['repeat_deviators']] \
        or ['None.']
    out += ['', '## Conformance by day', '', '| Day | Repositories | Conforming |', '|---|---|---|']
    out += [f"| {t['day']} | {t['projects']} | {t['conforming_pct']}% |" for t in s['trend']]
    out += ['', '## Conforming', '', ', '.join(p['project'] for p in s['projects'] if p['status'] == 'conforms') or 'None.']
    return '\n'.join(out) + '\n'


def from_gitlab(api, project, month):
    """Every successful daily scan's report in the month, from the jobs' artifacts."""
    days = month_days(month)
    reports = []
    for j in api.get(f'/projects/{project}/jobs', scope='success'):
        if j.get('name') != JOB or dt.date.fromisoformat(j['created_at'][:10]) not in days:
            continue
        with api._open(f"/projects/{project}/jobs/{j['id']}/artifacts/{urllib.parse.quote(ARTIFACT)}", {}) as r:
            reports.append(json.load(r))
    return reports


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--month', required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--from-dir')
    src.add_argument('--gitlab')
    ap.add_argument('--out-dir', default='.')
    a = ap.parse_args(argv)
    if a.from_dir:
        reports = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(a.from_dir, '*.json')))]
    else:
        from pipeline_guard import GitLab
        reports = from_gitlab(GitLab(os.environ['CI_API_V4_URL'], os.environ['GOVERNANCE_TOKEN']), a.gitlab, a.month)
    s = summarize(reports, a.month)
    json.dump(s, open(os.path.join(a.out_dir, 'branch-protection-monthly.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(a.out_dir, 'branch-protection-monthly.md'), 'w', encoding='utf-8').write(markdown(s))
    print(f"{s['month']}: {s['counts']}, oldest deviation {s['oldest_deviation_days']} days, {len(s['days_missing'])} days unscanned")
    return 0


if __name__ == '__main__':
    sys.exit(main())
