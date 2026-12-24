"""Combine every scanner's and tester's findings into one ranked list. AP-5.6.1 and AP-5.6.2,
under ASP Section 5.

The findings job runs this each day on the platform runner. It reads three stores that
already hold every finding, rather than each scanner:
  GitLab's vulnerability report   every project's SAST, IaC (KICS), secret detection,
                                  DAST, API fuzzing, dependency, and container findings,
                                  read through the group's GraphQL API. A tool that writes
                                  SARIF rather than a GitLab report is read with sarif().
  The service desk's VULN and     Dependency-Track's findings in fielded releases, ACAS's
  EXPO tickets                    findings on hosts, STIG Risk Tracking's open rules, and
                                  the attack surface service's exposures, each already
                                  placed in its VPMP tier by tier.py
  Dependency-Track's VEX          each release's CycloneDX VEX, whose not_affected and
                                  false_positive statements close a matching finding
It also reads the POA&M (tools/poam/poam.yaml), so a finding that has an item shows it.

Each finding becomes one record in a common schema: the application or asset, the
component's identity (a package URL, image digest, host, or file), the weakness (a CVE,
CWE, or rule), the source tools, and the VPMP tier. Records with the same component and
weakness merge into one, keeping every source. Within one application, an externally
reachable finding from DAST or API testing and a dependency, container, or host finding
together form an exposure path no single tool reports, and both are marked with it.

Ranking uses the enterprise remediation ranking (tools/risk/ranking.py) rather than a
scale of its own. A ticket keeps the tier tier.py set. A first-party finding with no CVE
takes its tier from the same decision table: not in KEV, public unless its application is
internal, unrated until the Security Team rates it at triage, and moved up for a
mission-critical or mission-essential application. Criticality comes from the
application inventory. A finding whose application or host has no rating there takes the
highest weight and is flagged, so the gap is fixed at the record.

Each run is compared with the previous run's records: a finding is new, persisting, or
resolved, and that comparison is what the dashboard trends.

Usage:
  python3.12 aggregate.py --gitlab NODES.json --tickets TICKETS.json --vex DIR [--kev KEV.json]
                          [--assets ROWS.json] [--previous PREVIOUS.json] [--on DATE] [--sarif DIR]
                          --out RUN.json [--events EVENTS.jsonl]
ROWS.json is the Assets export's inventory rows, for the criticality and exposure of a
host a ticket names.
"""
import argparse, datetime as dt, glob, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'vpmp'))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import ranking  # noqa: E402
import tier as vpmp  # noqa: E402
import vpmp_clock  # noqa: E402

# GitLab's report types, named as release_gate_inputs.py names them.
TYPES = {'SAST': 'sast', 'DEPENDENCY_SCANNING': 'dependency', 'CONTAINER_SCANNING': 'container', 'DAST': 'dast',
         'API_FUZZING': 'api_fuzzing', 'SECRET_DETECTION': 'secrets', 'CLUSTER_IMAGE_SCANNING': 'container'}
# Contrast's interactive findings were reached by a scan from outside the process (AP-3.2.2).
REACHABLE = {'dast', 'api_fuzzing', 'api_tests', 'contrast'}
UNDERLYING = {'dependency', 'container', 'dependency-track', 'acas'}
CVE = re.compile(r'\bCVE-\d{4}-\d{4,}\b')
TIER_LABEL = re.compile(r'^vpmp-(3-day-triage|3-day|14-day|60-day|next-upgrade|untiered)$')
# A project's group names its owning team when no inventory record does.
GROUP_OWNER = {'mt1': 'Mission Team 1', 'mt2': 'Mission Team 2', 'platform': 'Platform Team', 'ml': 'ML Team',
               'data': 'Data Team', 'security': 'Security Team'}
# The inventory's owner names, as the teams the reports and queues use.
TEAM = {'Platform': 'Platform Team', 'ML': 'ML Team', 'Data': 'Data Team', 'Security': 'Security Team',
        'Identity': 'Platform Team', 'Network': 'Platform Team'}
SEVERITIES = ['Critical', 'High', 'Medium', 'Low', 'Info', 'Unknown']


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def inventory():
    """Application key to (criticality, VPMP labels, owner) from the application inventory. The
    labels are the ones the release pipeline tags a Dependency-Track project with, from the
    application's intake record, so a first-party finding is tiered on the same inputs."""
    reg = y('infra', 'inventory', 'applications.yaml')
    out = {}
    for group in ('applications', 'models'):
        for k, r in (reg.get(group) or {}).items():
            labels = {r['mission_criticality']} if r.get('mission_criticality') else set()
            path = os.path.join(ROOT, 'infra', 'jira', 'records', str(r.get('intake')))
            if r.get('intake') and os.path.exists(path):
                try:
                    labels |= set(vpmp_clock.clock(y('infra', 'jira', 'records', r['intake']), source=r['intake']).split(','))
                except ValueError:
                    pass
            out.setdefault(k, (r.get('mission_criticality'), labels, TEAM.get(r.get('owner'), r.get('owner'))))
    return out


def hosts(rows):
    """Host name to (criticality, VPMP labels, owner) from the Assets export's inventory rows,
    the form infra/inventory/assets_export.py writes, for findings on hosts."""
    out = {}
    for r in rows:
        crit = r.get('mission-criticality')
        exposure = 'exposure-internal' if r.get('exposure') == 'internal' else 'exposure-public'
        out[r['name']] = (crit, {exposure} | ({crit} if crit else set()), r.get('owner-team'))
    return out


def application(project):
    """The application key a GitLab project path names: its last segment."""
    return project.rstrip('/').split('/')[-1]


def gitlab(nodes):
    """Records from GitLab GraphQL vulnerability nodes, each with its project's full path."""
    out = []
    for n in nodes:
        kind = TYPES.get(n.get('reportType'))
        if kind is None:
            continue
        if kind == 'sast' and (n.get('scanner') or {}).get('externalId') == 'kics':
            kind = 'iac'
        ids = n.get('identifiers') or [{}]
        weakness = next((i['externalId'] for i in ids if i.get('externalType') == 'cve'), None) \
            or next((f"CWE-{i['externalId'].split('-')[-1]}" for i in ids if i.get('externalType') == 'cwe'), None) \
            or ids[0].get('externalId', 'unknown')
        loc = n.get('location') or {}
        dep = (loc.get('dependency') or {}).get('package') or {}
        if dep.get('name'):
            component = f"{dep['name']}@{(loc.get('dependency') or {}).get('version', '')}"
        else:
            component = loc.get('image') or ((loc.get('hostname') or '') + (loc.get('path') or '')) or loc.get('file') or '-'
        project = n['project']['fullPath']
        out.append({'application': application(project), 'project': project, 'component': component, 'weakness': weakness,
                    'title': n.get('title', ''), 'severity': (n.get('severity') or 'Unknown').capitalize(), 'sources': [kind],
                    'opened': str(n.get('detectedAt', ''))[:10], 'state': n.get('state', 'DETECTED'), 'owner': n.get('owner')})
    return out


def sarif(doc, project, owner=None):
    """Records from a SARIF 2.1.0 log, for a tool that writes SARIF rather than a GitLab report."""
    out = []
    for run in doc.get('runs', []):
        tool = run['tool']['driver']['name'].lower()
        rules = {r['id']: r for r in run['tool']['driver'].get('rules', [])}
        for res in run.get('results', []):
            rule = rules.get(res.get('ruleId'), {})
            tags = (rule.get('properties') or {}).get('tags', [])
            weakness = next((t.split('/')[-1].upper().replace('CWE-', 'CWE-') for t in tags if 'cwe' in t.lower()), res.get('ruleId'))
            loc = (res.get('locations') or [{}])[0].get('physicalLocation', {})
            level = {'error': 'High', 'warning': 'Medium', 'note': 'Low'}.get(res.get('level', 'warning'), 'Unknown')
            out.append({'application': application(project), 'project': project, 'weakness': weakness,
                        'component': loc.get('artifactLocation', {}).get('uri', '-'), 'title': (res.get('message') or {}).get('text', ''),
                        'severity': level, 'sources': [tool], 'opened': '', 'state': 'DETECTED', 'owner': owner})
    return out


def tickets(rows):
    """Records from the VULN and EXPO tickets, which carry their VPMP tier."""
    out = []
    for t in rows:
        if t.get('status') == 'Done':
            continue
        labels = set(t.get('labels') or [])
        tier = t.get('tier') or next((m.group(1) for m in map(TIER_LABEL.match, labels) if m), 'untiered')
        weakness = t.get('cve') or (CVE.search(t.get('summary', '')) or [None])[0] or t['key']
        out.append({'application': t.get('application') or t.get('asset'), 'project': t.get('project'),
                    'component': t.get('component') or t.get('asset'), 'weakness': weakness, 'title': t.get('summary', weakness),
                    'severity': t.get('severity', 'Unknown'), 'sources': [t.get('source', 'acas')], 'opened': str(t['opened']),
                    'state': 'DETECTED', 'ticket': t['key'], 'tier': tier, 'due': str(t.get('due') or ''), 'labels': sorted(labels),
                    'owner': t.get('owner'), 'effort': t.get('effort')})
    return out


def vex_closed(paths):
    """(component, CVE) pairs a release's CycloneDX VEX says do not affect it."""
    closed = set()
    for p in paths:
        doc = json.load(open(p, encoding='utf-8'))
        refs = {c.get('bom-ref'): c.get('purl') or c.get('name') for c in doc.get('components', [])}
        for v in doc.get('vulnerabilities', []):
            if (v.get('analysis') or {}).get('state') in ('not_affected', 'false_positive'):
                for a in v.get('affects', []):
                    closed.add((refs.get(a['ref'], a['ref']), v['id']))
    return closed


def component_key(r):
    """A package URL without its qualifiers, a name@version, an image digest, or a host or file."""
    c = str(r['component'])
    if c.startswith('pkg:'):
        c = c.split('?')[0].split('#')[0]
        name, _, ver = c.rpartition('@')
        return f"{name.split('/')[-1]}@{ver}"
    if '@sha256:' in c:
        return c.split('@', 1)[1]
    return c


def merge(records, closed):
    """One record per component and weakness, keeping every source, the tier, and the ticket."""
    merged = {}
    closed = {(component_key({'component': c}), w) for c, w in closed}
    for r in records:
        if (component_key(r), r['weakness']) in closed:
            continue
        k = (r['application'], component_key(r), r['weakness'])
        if k not in merged:
            merged[k] = dict(r, sources=list(r['sources']))
            continue
        m = merged[k]
        m['sources'] = sorted(set(m['sources']) | set(r['sources']))
        for f in ('ticket', 'tier', 'due', 'labels', 'owner', 'effort', 'project'):
            if not m.get(f) and r.get(f):
                m[f] = r[f]
        if SEVERITIES.index(r['severity']) < SEVERITIES.index(m['severity']):
            m['severity'] = r['severity']
        if r.get('opened') and (not m.get('opened') or r['opened'] < m['opened']):
            m['opened'] = r['opened']
    return list(merged.values())


def correlate(records):
    """Mark each exposure path: a reachable finding and an underlying one in the same application."""
    by_app = {}
    for r in records:
        by_app.setdefault(r['application'], []).append(r)
    for app, rs in by_app.items():
        reach = [r for r in rs if set(r['sources']) & REACHABLE]
        under = [r for r in rs if set(r['sources']) & UNDERLYING]
        if reach and under:
            for r in reach + under:
                r['exposure_path'] = f'{app}: {len(reach)} reachable, {len(under)} underlying'
    return records


def place(records, inv, kev, directives, t):
    """Each record's tier, KEV flag, directive date, criticality, and the ranking's fields."""
    for r in records:
        crit, known, owner = inv.get(r['application'], (None, set(), None))
        group = next((g for g in str(r.get('project') or '').split('/') if g in GROUP_OWNER), None)
        r['owner'] = r.get('owner') or owner or GROUP_OWNER.get(group) or 'unassigned'
        r['criticality_known'] = crit is not None
        r['criticality'] = crit or 'mission-critical'
        r['kev'] = r['weakness'] in kev
        if not r.get('tier') or r['tier'] == 'untiered':
            x = vpmp.inputs(t, set(r.get('labels') or []) | known, None)
            r['tier'] = vpmp.decide(t, x['exposed'], r['kev'], x['automatable'], x['total'], x['move_up'])
        d = next((d for d in directives if r['weakness'] in (d.get('cves') or []) and d.get('status') != 'compliant'), None)
        r.update(id=r.get('ticket') or 'F-' + hashlib.sha256(stable_id(r).encode()).hexdigest()[:10],
                 kind='vulnerability', vpmp_tier=r['tier'], directive_date=str(d['compliance_date']) if d else None,
                 effort=r.get('effort') or 'under-a-day', deadline=r.get('due') or None, ccsd_rows=[])
        if not r['deadline'] and r.get('opened'):
            r['deadline'] = vpmp.due(t, r['tier'], dt.date.fromisoformat(r['opened'])).isoformat()
    return records


def stable_id(r):
    """A record's identity across runs."""
    return f"{r['application']}|{component_key(r)}|{r['weakness']}"


def compare(current, previous):
    """Mark each record new or persisting, and return the previous records now resolved."""
    before = {stable_id(r): r for r in previous}
    now = {stable_id(r) for r in current}
    for r in current:
        r['trend'] = 'persisting' if stable_id(r) in before else 'new'
    return [dict(before[k], trend='resolved') for k in sorted(set(before) - now)]


def poam_links(records, items):
    by_ref = {}
    for it in items:
        if it.get('status') == 'Completed':
            continue
        ref = str((it.get('source') or {}).get('ref', ''))
        for token in re.findall(r'[A-Z]+-\d+(?:-\d+)?', ref):
            by_ref[token] = it['id']
    for r in records:
        r['poam'] = by_ref.get(r.get('ticket')) or by_ref.get(r['weakness'])
    return records


def run(nodes, ticket_rows, vex_paths, kev, previous, on, sarif_docs=(), asset_rows=()):
    t = vpmp.load()
    directives = y('infra', 'vpmp', 'directives.yaml')['directives']
    records = gitlab([n for n in nodes if n.get('state') in ('DETECTED', 'CONFIRMED')]) + tickets(ticket_rows)
    for project, doc in sarif_docs:
        records += sarif(doc, project)
    records = correlate(merge(records, vex_closed(vex_paths)))
    records = place(records, {**hosts(asset_rows), **inventory()}, kev, directives, t)
    records = poam_links(records, y('tools', 'poam', 'poam.yaml')['items'])
    ranked = ranking.rank(records)
    for n, r in enumerate(ranked, 1):
        r['rank'] = n
        r['past_due'] = bool(r.get('deadline')) and r['deadline'] < on
    resolved = compare(ranked, previous)
    return {'on': on, 'findings': ranked, 'resolved': resolved,
            'summary': {'open': len(ranked), 'new': sum(r['trend'] == 'new' for r in ranked), 'resolved': len(resolved),
                        'past_due': sum(r['past_due'] for r in ranked), 'exposure_paths': sum(1 for r in ranked if r.get('exposure_path')),
                        'unrated_criticality': sum(not r['criticality_known'] for r in ranked)}}


def events(result):
    """The run's Splunk events, one per open or resolved finding and one summary."""
    keep = ('id', 'rank', 'rank_class', 'score', 'application', 'project', 'component', 'weakness', 'title', 'severity',
            'sources', 'vpmp_tier', 'kev', 'directive_date', 'criticality', 'criticality_known', 'deadline', 'past_due',
            'ticket', 'poam', 'exposure_path', 'trend', 'owner', 'opened')
    time = f"{result['on']}T06:00:00Z"
    out = [{'time': time, 'kind': 'finding', **{k: r.get(k) for k in keep}} for r in result['findings']]
    out += [{'time': time, 'kind': 'finding', **{k: r.get(k) for k in keep}, 'trend': 'resolved'} for r in result['resolved']]
    out.append({'time': time, 'kind': 'summary', **result['summary']})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--gitlab', required=True)
    ap.add_argument('--tickets', required=True)
    ap.add_argument('--vex', default=None)
    ap.add_argument('--kev', default=None)
    ap.add_argument('--previous', default=None)
    ap.add_argument('--assets', default=None)
    ap.add_argument('--on', default=dt.date.today().isoformat())
    ap.add_argument('--out', required=True)
    ap.add_argument('--events', default=None)
    ap.add_argument('--sarif', default=None)
    a = ap.parse_args(argv)
    load = lambda p: json.load(open(p, encoding='utf-8'))
    kev = {v['cveID'] for v in load(a.kev)['vulnerabilities']} if a.kev else set()
    previous = load(a.previous)['findings'] if a.previous and os.path.exists(a.previous) else []
    vex = sorted(glob.glob(os.path.join(a.vex, '*.json'))) if a.vex else []
    # collect.py names each SARIF file for its project path, with ~ for each slash.
    docs = [(os.path.basename(p).split('__')[0].replace('~', '/'), load(p)) for p in sorted(glob.glob(os.path.join(a.sarif, '*.sarif')))] if a.sarif else ()
    result = run(load(a.gitlab), load(a.tickets), vex, kev, previous, a.on, sarif_docs=docs, asset_rows=load(a.assets) if a.assets else ())
    json.dump(json.loads(json.dumps(result, default=str)), open(a.out, 'w', encoding='utf-8'), indent=1)
    if a.events:
        with open(a.events, 'w', encoding='utf-8') as f:
            for e in events(result):
                f.write(json.dumps(e, default=str) + '\n')
    s = result['summary']
    print(f"{s['open']} open findings ranked, {s['new']} new, {s['resolved']} resolved, {s['past_due']} past due, "
          f"{s['exposure_paths']} on an exposure path, {s['unrated_criticality']} with no criticality on record")
    return 0


if __name__ == '__main__':
    sys.exit(main())
