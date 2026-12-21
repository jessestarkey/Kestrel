"""Propose each week's tuning actions from the alert quality report. DE-1.1.4.

The Alert quality by rule report writes one row per rule: its findings over the last 30
days, how many closed as incidents, as explained, and as false positives, how many shared
an incident record with another rule's finding, and the median minutes to disposition.
This script applies native.yaml's quality thresholds to each row and proposes at most one
action per rule, the first of these that applies:
  rewrite   false positives reach false_positive_rate, so the logic is rewritten or a
            suppression with an expiry is made
  merge     findings sharing an incident with another rule reach duplicate_rate
  re-tier   every finding was explained, at explained_rate or above, with no incident, so
            the rule moves to the review queue rather than paging anyone
  attention the median disposition takes longer than the severity's target, so the
            review looks at why analysts take so long on it
A rule with fewer than min_findings is left alone. The weekly detection review decides
each proposal, and every change it makes is a merge request.

  python alert_quality.py QUALITY.csv   prints the proposals as JSON
"""
import csv, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def quality(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'native.yaml'), encoding='utf-8'))['quality']


def propose(rows, q):
    out = []
    for r in rows:
        n = int(r['findings'])
        if n < q['min_findings']:
            continue
        inc, exp, fp, shared = (int(r[k]) for k in ('incidents', 'explained', 'false_positives', 'shared'))
        minutes = float(r['median_minutes'] or 0)
        target = q['disposition_hours'].get(r.get('severity', ''), 0) * 60
        if fp / n >= q['false_positive_rate']:
            action, why = 'rewrite', f'{fp} of {n} findings were false positives'
        elif shared / n >= q['duplicate_rate']:
            action, why = 'merge', f'{shared} of {n} findings shared an incident record with another rule'
        elif inc == 0 and exp / n >= q['explained_rate']:
            action, why = 're-tier', f'{exp} of {n} findings were explained and none was an incident'
        elif target and minutes > target:
            action, why = 'attention', f'the median disposition took {minutes:.0f} minutes against a target of {target:.0f}'
        else:
            continue
        out.append({'rule': r['rule_name'], 'severity': r.get('severity'), 'action': action, 'why': why})
    return out


if __name__ == '__main__':
    rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8', newline='')))
    print(json.dumps(propose(rows, quality()), indent=2))
