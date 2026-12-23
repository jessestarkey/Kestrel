"""Decide one target's output window against its certified reference, and act on it.
AI-9.1.1 and AI-9.1.2, under AISP Section 7 and infra/model-monitoring/output-drift.yaml.

decide() applies five rules to one window.
  (1) The reference is the one recorded with the version now serving, by digest, or no
      decision is made.
  (2) The window excludes canary and test traffic and holds the minimum samples. A
      segment below its own minimum is skipped rather than decided.
  (3) Each metric is measured per segment against the same segment of the reference, or
      the reference's whole population where it holds no such segment. A distribution
      metric is a Jensen-Shannon distance, a rate metric the change in its share, an
      accuracy drop the fall in points where ground truth returned, and a recall floor
      the window's recall itself.
  (4) A metric past its critical limit is critical at once. A metric past its alert limit
      counts a streak, carried from the previous window's state, and alerts once the
      streak reaches the limits' persistence.
  (5) The target's level is its worst metric's.
act() turns a level into the actions output-drift.yaml names, and start() runs them: a
retraining cycle through the training project's pipeline trigger with the job's own
token, and a kill through tools/ai/kill_switch.py with the switch the canary register
names for the target. record() is the window's app index record for the dashboard.

Usage:
  output_drift.py decide TARGET REFERENCE.json WINDOW.json STATE.json OUT.json
Exit 0 with no finding, 1 with a finding, and 2 when no decision can be made.
"""
import json, os, subprocess, sys, urllib.parse, urllib.request
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
from input_drift import js_distance  # noqa: E402
import kill_switch  # noqa: E402

DISTRIBUTIONS = {'class_balance', 'confidence', 'length'}
RATES = {'rejection_rate', 'refusal_rate', 'withheld_rate'}
LEVELS = ['none', 'alert', 'critical']
GITLAB = os.environ.get('CI_SERVER_URL', 'https://gitlab.kestrel.mil')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def register():
    return y('infra', 'model-monitoring', 'output-drift.yaml')


def limits(target, reg, cards):
    m = reg['models'][target]
    return cards['cards'][target]['drift_limits'] if m['limits_from'] == 'card' else m['limits']


def measure(metric, ref, win):
    """The metric's value for one segment, or None where the window cannot give it."""
    if metric in DISTRIBUTIONS:
        return js_distance(ref[metric], win[metric]) if metric in win and metric in ref else None
    if metric in RATES:
        return abs(win[metric] - ref[metric]) if metric in win and metric in ref else None
    if metric == 'accuracy_drop_points':
        return round((ref['accuracy'] - win['accuracy']) * 100, 2) if win.get('accuracy') is not None and 'accuracy' in ref else None
    if metric == 'recall_floor':
        return win.get('recall')
    raise ValueError(f'{metric} is not a metric the monitor knows')


def past(metric, value, lim):
    """'critical', 'alert', or 'none' for one value against its limits."""
    if metric == 'recall_floor':
        return 'critical' if value < lim['critical'] else 'alert' if value < lim['alert'] else 'none'
    return 'critical' if value > lim['critical'] else 'alert' if value > lim['alert'] else 'none'


def decide(target, ref, win, state, reg, cards):
    """(level, findings, new_state). level is none, alert, critical, or undecided."""
    cfg, s = reg['models'][target], reg['defaults']
    lim = limits(target, reg, cards)
    # (1)
    if ref.get('version_digest') != win.get('serving_digest'):
        return 'undecided', [{'reason': 'the reference is not the one recorded with the serving version'}], state
    # (2)
    if set(reg['excluded_traffic']) - set(win.get('excluded') or []):
        return 'undecided', [{'reason': 'the window does not exclude canary and test traffic'}], state
    if (win.get('samples') or 0) < s['min_samples']:
        return 'undecided', [{'reason': f"{win.get('samples')} samples, below the minimum {s['min_samples']}"}], state
    findings, new_state, worst = [], {}, 'none'
    for seg, w in sorted((win.get('segments') or {}).items()):
        if (w.get('samples') or 0) < s['segment_min_samples']:
            continue
        r = (ref.get('segments') or {}).get(seg) or ref['segments']['all']
        for metric in cfg['metrics']:
            value = measure(metric, r, w)
            key = f'{seg}/{metric}'
            if value is None:
                new_state[key] = state.get(key, 0)
                continue
            # (3) and (4)
            hit = past(metric, value, lim[metric])
            streak = state.get(key, 0) + 1 if hit != 'none' else 0
            new_state[key] = streak
            level = 'critical' if hit == 'critical' else 'alert' if hit == 'alert' and streak >= lim['persistence_windows'] else 'none'
            if hit != 'none':
                findings.append({'segment': seg, 'metric': metric, 'value': round(value, 4), 'limit': lim[metric][hit],
                                 'level': level, 'streak': streak})
            # (5)
            worst = max(worst, level, key=LEVELS.index)
    return worst, findings, new_state


def switches():
    return {t['id']: t.get('switch') for t in y('infra', 'model-monitoring', 'canaries.yaml')['targets']}


def act(target, level, reg, sw=None):
    """The actions for one target's level, each ready for start()."""
    if level not in ('alert', 'critical'):
        return []
    sw = switches() if sw is None else sw
    out = []
    for a in reg['actions'][level]:
        if a == 'open-retraining':
            out.append({'action': a, 'target': target, 'project': reg['actions']['retraining']['projects'][target]})
        elif a == 'kill-switch':
            if sw.get(target):
                out.append({'action': a, 'target': target, 'switch': sw[target]})
            else:
                out.append({'action': 'alert-owners', 'target': target, 'reason': 'no kill switch, so the owning team acts'})
        else:
            out.append({'action': a, 'target': target})
    return out


def start(decision, level, token, opener=urllib.request.urlopen, subscription=None, runner=subprocess.run):
    """Run one action. alert-owners needs nothing here, since the failed job raises it."""
    if decision['action'] == 'kill-switch':
        sw = decision['switch']
        req, refusal = kill_switch.request(sw['name'], sw['value'], f"output drift at its {level} limit on {decision['target']}",
                                           subscription or os.environ.get('ML_PROD_SUBSCRIPTION', ''))
        if refusal:
            raise RuntimeError(refusal)
        return runner(['az', 'rest', '--method', 'put', '--url', req['url'], '--body', json.dumps(req['body'])])
    if decision['action'] != 'open-retraining':
        return None
    form = {'token': token, 'ref': 'main', 'variables[KESTREL_ACTION]': 'retraining-candidate',
            'variables[KESTREL_TARGET]': decision['target'], 'variables[KESTREL_REASON]': f'output drift at its {level} limit'}
    url = f"{GITLAB}/api/v4/projects/{urllib.parse.quote(decision['project'], safe='')}/trigger/pipeline"
    return opener(urllib.request.Request(url, data=urllib.parse.urlencode(form).encode(), method='POST'))


def record(target, level, findings, win, release):
    """The window's record for the app index, under the logging schema's model class."""
    return {'app': 'model-monitoring', 'release': release, 'env': 'prod', 'class': 'model', 'action': 'output-window',
            'result': 'failure' if level in ('alert', 'critical') else 'success' if level == 'none' else 'error',
            'user': 'kestrel-canary', 'src': 'model-monitoring schedule', 'model': target,
            'object': win.get('serving_digest'), 'reason': level, 'drift_findings': findings}


if __name__ == '__main__':
    if len(sys.argv) != 7 or sys.argv[1] != 'decide':
        sys.exit(__doc__)
    target = sys.argv[2]
    ref, win = (json.load(open(f, encoding='utf-8')) for f in sys.argv[3:5])
    state = json.load(open(sys.argv[5], encoding='utf-8')) if os.path.exists(sys.argv[5]) else {}
    reg, cards = register(), y('tools', 'ai', 'model-cards.yaml')
    level, findings, new_state = decide(target, ref, win, state, reg, cards)
    actions = act(target, level, reg)
    for a in actions:
        start(a, level, os.environ.get('CI_JOB_TOKEN', ''))
    json.dump({'model': target, 'level': level, 'findings': findings, 'actions': actions, 'state': new_state,
               'record': record(target, level, findings, win, os.environ.get('CI_COMMIT_TAG', 'unreleased'))},
              open(sys.argv[6], 'w', encoding='utf-8'), indent=2)
    print(f'{target}: {level}' + ''.join(f"\n  {f}" for f in findings))
    sys.exit({'none': 0, 'alert': 1, 'critical': 1}.get(level, 2))
