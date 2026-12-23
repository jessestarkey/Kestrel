"""Right-size each AI agent's tool grants from what its sessions actually call. ID-3.3.4,
under the rightsizing section of infra/identity/agents.yaml and AMP Section 4.

The input is the agents' tool-call records over the window, exported each day from the
app index by the search below, as a JSON list of {"app", "tool", "time", "disposition"}:

    index=app sourcetype="kestrel:app" class=agent action=tool-call disposition=dispatched earliest=-90d
    | stats latest(_time) AS time BY app tool

A registered tool no dispatched call used inside the window is proposed for removal to the
agent's owning team, which removes it through a merge request to the register and the
action contracts. A tool is never proposed before a full window has passed since the agent
was registered. A dispatched call to a tool the registration does not hold is a finding
for the ISSO, since the gateway and the analyzer should have refused it, and exits 1.
Right-sizing only removes reach. Growth goes back through registration.

  python infra/identity/agent_scope.py RECORDS.json --as-of YYYY-MM-DD [--report OUT.json]
"""
import datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=os.path.join(HERE, 'agents.yaml')):
    return yaml.safe_load(open(path, encoding='utf-8'))


def as_date(v):
    try:
        return dt.date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def decide(reg, records, today):
    window = dt.timedelta(days=reg['rightsizing']['unused_after_days'])
    by_app = {a['application']: a for a in reg['agents']}
    last = {}
    findings = []
    for r in records:
        agent = by_app.get(r.get('app'))
        when = as_date(r.get('time'))
        if agent is None or when is None or r.get('disposition', 'dispatched') != 'dispatched':
            continue
        if r.get('tool') not in agent['tools']:
            findings.append(f"{agent['id']} ran {r.get('tool')}, which its registration does not hold")
            continue
        key = (agent['id'], r['tool'])
        last[key] = max(last.get(key, when), when)
    proposals = []
    for a in reg['agents']:
        registered = as_date(a.get('registered'))
        if registered is None or today - registered < window:
            continue
        for tool in a['tools']:
            used = last.get((a['id'], tool))
            if used is None or today - used >= window:
                proposals.append({'agent': a['id'], 'tool': tool, 'owner': a['owner'], 'last_used': str(used) if used else 'never',
                                  'decide_by': str(today + dt.timedelta(days=reg['rightsizing']['owner_decides_within_days']))})
    return proposals, findings


def main(argv):
    if len(argv) < 3 or argv[1] != '--as-of':
        sys.exit(__doc__)
    today = dt.date.fromisoformat(argv[2])
    proposals, findings = decide(load(), json.load(open(argv[0], encoding='utf-8')), today)
    if '--report' in argv:
        json.dump({'as_of': str(today), 'proposals': proposals, 'findings': findings},
                  open(argv[argv.index('--report') + 1], 'w', encoding='utf-8'), indent=1)
    for p in proposals:
        print(f"PROPOSE removing {p['tool']} from {p['agent']}: last used {p['last_used']}, {p['owner']} decides by {p['decide_by']}")
    for f in findings:
        print('FINDING', f)
    print(f'{len(proposals)} grants proposed for removal, {len(findings)} findings')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
