"""Backtest changed detection rules over retained telemetry before they are promoted.
DE-1.3.6, under infra/detection/correlation.yaml and CMP Section 11.

The protected detection-deploy job runs this in three steps:
  plan    compares the rule versions live on the head, which each saved search carries as
          kestrel_rule_version, with the rules being deployed, and writes one Splunk search
          job per new or changed rule.
          Each job runs the rule's own search over the backtest window instead of its
          schedule window.
  judge   reads each job's result: the rows it returned and whether it ran. A rule that
          fails to run, or whose rows per day exceed its severity's budget, stops the
          promotion. Rows are the distinct entities a rule would raise, which is what
          suppression leaves of its findings, so the budget measures analyst load.
  A removed rule needs no backtest, and the plan lists it so the deploy removes it too.

  python backtest.py plan deployed.json [HEAD_DETECTIONS_DIR] > plan.json
  python backtest.py judge plan.json results.json
deployed.json maps each live rule's name to its version, and results.json maps each
planned rule's name to {"ran": true|false, "rows": N}.
"""
import glob, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from render import rule_version  # noqa: E402


def rules(directory):
    out = {}
    for path in sorted(glob.glob(os.path.join(directory, '*.yaml'))):
        for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
            out[d['name']] = d
    return out


def settings():
    return yaml.safe_load(open(os.path.join(ROOT, 'infra', 'detection', 'correlation.yaml'), encoding='utf-8'))['rules']['backtest']


def versions(rule_set):
    """Each rule's name and version, the shape deployed.json takes."""
    return {n: rule_version(d) for n, d in rule_set.items()}


def plan(base, head, cfg):
    """The jobs for every new or changed rule, and the names of removed rules. base maps
    each live rule's name to its version."""
    jobs = []
    for name, d in sorted(head.items()):
        if base.get(name) == rule_version(d):
            continue
        jobs.append({'rule': name, 'version': rule_version(d), 'severity': d['severity'],
                     'new': name not in base,
                     'job': {'search': d['search'].strip() if d['search'].lstrip().startswith('|') else 'search ' + d['search'].strip(),
                             'earliest_time': f"-{cfg['window_days']}d@d", 'latest_time': '@d', 'exec_mode': 'blocking'}})
    return {'window_days': cfg['window_days'], 'jobs': jobs, 'removed': sorted(set(base) - set(head))}


def judge(p, results, cfg):
    """Why each planned rule may not be promoted. Empty when every rule passes."""
    problems = []
    for j in p['jobs']:
        r = results.get(j['rule'])
        if not r or not r.get('ran'):
            problems.append(f"{j['rule']}: did not run over the backtest window")
            continue
        per_day = r['rows'] / p['window_days']
        limit = cfg['budget_per_day'][j['severity']]
        if per_day > limit:
            problems.append(f"{j['rule']}: would raise {per_day:.1f} {j['severity']} findings a day, over its budget of {limit}")
    return problems


if __name__ == '__main__':
    cfg = settings()
    if sys.argv[1] == 'plan':
        head = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'detections')
        print(json.dumps(plan(json.load(open(sys.argv[2], encoding='utf-8')), rules(head), cfg), indent=1))
    elif sys.argv[1] == 'judge':
        problems = judge(json.load(open(sys.argv[2], encoding='utf-8')), json.load(open(sys.argv[3], encoding='utf-8')), cfg)
        if problems:
            sys.exit('\n'.join(problems))
        print('every changed rule ran within its budget')
