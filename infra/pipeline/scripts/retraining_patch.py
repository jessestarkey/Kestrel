"""Decide how each open retraining finding closes. AI-7.1.2.

The daily retraining-patch job reads the open VULN tickets labeled retraining, with the
tier and due date the VPMP tiering job set, and decides one action for each:
  rebuild    the component is an image the program builds and the finding has a fixed
             version outside the framework packages, so the job rebuilds the image from
             its patched base and opens the merge request (infra/pipeline/retraining.yaml)
  dependency the fix moves a framework package, which changes what a model learns, so it
             goes through Dependency Update/Patch Policy Enforcement and revalidation
  provider   the component is managed by its provider or vendor, so the ticket waits on
             their fix under VPMP Section 1
  wait       no fixed version exists yet
Any finding past the register's share of its deadline, by elapsed days, is also escalated
to the ML Team lead and the ISSM, whatever its action. The job then fails, and Splunk
raises the failure (infra/splunk/detections/retraining-pipeline.yaml).

  python retraining_patch.py TICKETS.json TODAY --actions actions.json
TICKETS is the nightly findings run's ticket rows, of which only those labeled retraining
are read.
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    return yaml.safe_load(open(os.path.join(HERE, 'retraining.yaml'), encoding='utf-8'))


def from_rows(rows):
    """Tickets from the findings run's ticket rows (infra/findings/collect.py), keeping those
    labeled retraining, in the shape decide() reads."""
    out = []
    for r in rows:
        labels = r.get('labels') or []
        if 'retraining' not in labels:
            continue
        comp = next((l[len('retraining-'):] for l in labels if l.startswith('retraining-')), None)
        pkg = re.search(r'\(([^)]+)\)\s*$', r.get('summary', ''))
        out.append({'key': r['key'], 'component': comp, 'package': pkg.group(1) if pkg else None,
                    'fixed_version': 'fix-available' in labels, 'discovered': r['opened'], 'due': r['due']})
    return out


def decide(reg, tickets, today):
    p = reg['patching']
    projects = {x['component']: x['project'] for x in p['projects']}
    out = []
    for t in tickets:
        comp, pkg = t['component'], (t.get('package') or '').lower()
        if pkg in p['framework_packages']:
            action = 'dependency'
        elif comp not in p['rebuilds']:
            action = 'provider'
        elif not t.get('fixed_version'):
            action = 'wait'
        else:
            action = 'rebuild'
        opened = dt.date.fromisoformat(str(t['discovered'])[:10])
        due = dt.date.fromisoformat(str(t['due'])[:10])
        span = max((due - opened).days, 1)
        escalate = (today - opened).days >= p['escalate_at'] * span
        out.append({'key': t.get('key'), 'component': comp, 'action': action, 'project': projects.get(comp) if action == 'rebuild' else None,
                    'escalate': escalate,
                    'escalate_to': p['escalate_to'] if escalate else []})
    return out


def main(argv):
    if len(argv) != 4 or argv[2] != '--actions':
        sys.exit(__doc__)
    tickets = json.load(open(argv[0], encoding='utf-8'))
    if tickets and 'component' not in tickets[0]:
        tickets = from_rows(tickets)
    actions = decide(load(), tickets, dt.date.fromisoformat(argv[1]))
    json.dump(actions, open(argv[3], 'w', encoding='utf-8'), indent=1)
    rebuild = sorted({a['component'] for a in actions if a['action'] == 'rebuild'})
    late = [a for a in actions if a['escalate']]
    for a in late:
        print(f"ESCALATE {a['key']} on {a['component']}: past half its VPMP deadline, to {', '.join(a['escalate_to'])}")
    print(f"rebuild: {', '.join(rebuild) or 'none'}, escalated: {len(late)}")
    sys.exit(1 if late else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
