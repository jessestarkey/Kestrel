"""Evaluate a release candidate against the ASD STIG. AP-3.3.2 and AP-3.3.3, under ASP Section 5.

DISA publishes no SCAP content for the ASD STIG, so this scan decides each rule from what
the pipeline already found, under infra/policy/asd-stig/mapping.yaml:

  - An automated rule is open when a SAST or DAST finding carries one of its CWE IDs, or a
    stage conformance setting it reads failed. It is not a finding when every source it
    names was read and none shows a problem. A rule whose sources were not all read falls
    back to a reviewer's decision.
  - A manual rule takes the reviewer's decision for the release from STIG Manager's
    review export. Only a submitted or accepted review counts.
  - A rule with neither is not reviewed. It is never counted as passing.
  - A not applicable rule stays so. A rule under an unexpired deviation for the project
    is exempt. A deviation past its expiry no longer exempts anything.

Two outputs follow. --results holds every rule's status, which compliance reporting and
STIG Risk Tracking read. --report is a GitLab security report of scan type asd_stig,
holding each open or not reviewed rule at its category's severity, which the release
gate reads. An open or unreviewed CAT I or CAT II blocks the release there (AP-3.3.3).
--stigman writes the automated results as STIG Manager reviews, for the importer.

Usage: asd_stig_scan.py --project PATH --release TAG [--sast FILE]... [--dast FILE]...
       [--runtime runtime-baseline-result.json] [--manual reviews.json]
       --results FILE --report FILE [--stigman FILE] [--today DATE|clock] [--root DIR]
"""
import argparse, datetime as dt, json, os, re, sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PASSING = {'pass', 'admission', 'waived'}
COUNTED = {'submitted', 'accepted'}


def day(value, root):
    if value == 'clock':
        value = json.load(open(os.path.join(root, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    return dt.date.fromisoformat(str(value))


def cwes(v):
    """The CWE numbers a GitLab finding carries in its identifiers."""
    out = set()
    for i in v.get('identifiers') or []:
        if str(i.get('type', '')).lower() == 'cwe':
            m = re.search(r'(\d+)', str(i.get('value', '')))
            if m:
                out.add(int(m[1]))
    return out


def findings_by_cwe(reports):
    by = {}
    for r in reports:
        for v in r.get('vulnerabilities') or []:
            for c in cwes(v):
                by.setdefault(c, []).append(v.get('name') or v.get('message') or v.get('id', ''))
    return by


def reviews_by_rule(manual):
    out = {}
    for r in manual or []:
        label = r.get('status', {}).get('label') if isinstance(r.get('status'), dict) else r.get('status')
        if label in COUNTED and r.get('result') in ('pass', 'fail', 'notapplicable'):
            out[r['ruleId']] = r
    return out


def deviation_holds(e, project, today, root):
    if e.get('projects') != 'all' and project not in (e.get('projects') or []):
        return False
    return day(e['expires'], root) >= today


def evaluate(mapping, stig, project, sast, dast, runtime, manual, today, root=ROOT):
    by_cwe = findings_by_cwe(sast + dast)
    have_findings = bool(sast or dast)
    settings = (runtime or {}).get('settings') or {}
    reviews = reviews_by_rule(manual)
    results = []
    for rule in stig['rules']:
        e = mapping['rules'][rule['stig_id']]
        out = {'stig_id': rule['stig_id'], 'vid': rule['vid'], 'rule_id': rule['rule_id'], 'category': rule['severity_cat'], 'title': rule['title']}
        st, detail = 'not_reviewed', 'no reviewer has decided it for this release'
        if e['status'] == 'not_applicable':
            st, detail = 'not_applicable', e['rationale']
        elif e['status'] == 'deviation':
            if deviation_holds(e, project, today, root):
                st, detail = 'exempt', f"deviation {e['decision']}, expires {e['expires']}"
            else:
                st, detail = 'open', f"its deviation does not cover {project} on {today}, so it must be fixed or decided again"
        else:
            decided = False
            if e['check'] == 'automated':
                src = e.get('sources') or {}
                hits = [f'CWE-{c}: {n}' for c in src.get('cwe') or [] for n in by_cwe.get(c, [])]
                hits += [f'{s}: {settings[s]["detail"]}' for s in src.get('runtime') or []
                         if s in settings and settings[s]['status'] not in PASSING]
                read = (not src.get('cwe') or have_findings) and all(s in settings for s in src.get('runtime') or [])
                if hits:
                    st, detail, decided = 'open', '; '.join(hits), True
                elif read:
                    st, detail, decided = 'not_a_finding', 'every source read, with no finding', True
            if not decided and rule['rule_id'] in reviews:
                r = reviews[rule['rule_id']]
                st = {'pass': 'not_a_finding', 'fail': 'open', 'notapplicable': 'not_applicable'}[r['result']]
                detail = f"reviewed in STIG Manager: {r.get('detail') or r['result']}"
        out.update(status=st, detail=detail, check=e.get('check', e['status']))
        results.append(out)
    return results


def gitlab_report(results, mapping, release):
    vulns = []
    for r in results:
        if r['status'] not in ('open', 'not_reviewed'):
            continue
        what = 'open' if r['status'] == 'open' else 'not reviewed'
        vulns.append({
            'id': f"asd-stig-{r['stig_id']}-{release}",
            'name': f"{r['stig_id']} {what}: {r['title']}",
            'description': r['detail'],
            'severity': mapping['severity'][r['category']],
            'identifiers': [{'type': 'asd_stig', 'name': r['stig_id'], 'value': r['stig_id']},
                            {'type': 'stig_rule', 'name': r['vid'], 'value': r['rule_id']}],
            'location': {'file': 'infra/policy/asd-stig/mapping.yaml'},
        })
    return {'version': '15.0.0', 'scan': {'type': 'asd_stig', 'status': 'success',
                                         'analyzer': {'id': 'kestrel-asd-stig', 'name': 'KESTREL ASD STIG scan', 'vendor': {'name': 'KESTREL'}, 'version': mapping['version']},
                                         'scanner': {'id': 'kestrel-asd-stig', 'name': 'KESTREL ASD STIG scan', 'vendor': {'name': 'KESTREL'}, 'version': mapping['version']}},
            'vulnerabilities': vulns}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--release', required=True)
    ap.add_argument('--sast', action='append', default=[])
    ap.add_argument('--dast', action='append', default=[])
    ap.add_argument('--runtime')
    ap.add_argument('--manual')
    ap.add_argument('--results', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--stigman')
    ap.add_argument('--today', default=dt.date.today().isoformat())
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    pol = os.path.join(a.root, 'infra', 'policy', 'asd-stig')
    mapping = yaml.safe_load(open(os.path.join(pol, 'mapping.yaml'), encoding='utf-8'))
    stig = json.load(open(os.path.join(pol, mapping['stig']), encoding='utf-8'))
    read = lambda paths: [json.load(open(p, encoding='utf-8')) for p in paths]  # noqa: E731
    runtime = json.load(open(a.runtime, encoding='utf-8')) if a.runtime else None
    manual = json.load(open(a.manual, encoding='utf-8')) if a.manual else []
    results = evaluate(mapping, stig, a.project, read(a.sast), read(a.dast), runtime, manual, day(a.today, a.root), a.root)
    json.dump({'project': a.project, 'release': a.release, 'stig': f"V{stig['version']}R{stig['release']}", 'results': results},
              open(a.results, 'w', encoding='utf-8'), indent=1)
    json.dump(gitlab_report(results, mapping, a.release), open(a.report, 'w', encoding='utf-8'), indent=1)
    if a.stigman:
        auto = [{'ruleId': r['rule_id'], 'result': 'pass' if r['status'] == 'not_a_finding' else 'fail', 'detail': r['detail'][:32000],
                 'comment': '', 'autoResult': True} for r in results if r['check'] == 'automated' and r['status'] in ('open', 'not_a_finding')]
        json.dump(auto, open(a.stigman, 'w', encoding='utf-8'), indent=1)
    counts = {}
    for r in results:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    print(f"{a.project} {a.release}: ASD STIG V{stig['version']}R{stig['release']}, "
          + ', '.join(f'{v} {k}' for k, v in sorted(counts.items())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
