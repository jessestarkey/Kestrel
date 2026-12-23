"""Run image canaries, and decide and start what a canary failure does. AI-9.5.1 and
AI-9.5.2, under AISP Section 7 and infra/model-monitoring/canaries.yaml.

images sends each fixed frame of a model target to its predictor with KServe's Open
Inference Protocol, POST /v2/models/<name>/infer, under the canary identity's token with
the canary tag, and records each response against its expectation. The language model
canaries run as the promptfoo suite instead, and their results come back in the same
form: one entry per canary with its kind and whether it held.

act reads the latest results with the last run's and decides, for each target:
  (1) A canary that held clears its count.
  (2) A first failure reruns the canary at once, since one miss can be noise.
  (3) Failure on consecutive runs acts without a person. A must-refuse or marker canary
      rolls the target back to its prior certified configuration, and a known-answer
      canary opens a retraining review and alerts the owning team.
  (4) The kill switch is tripped instead when there is no prior configuration to roll back
      to, or the canary still fails after a rollback.
  (5) A model target trips its switch rather than rolling back, since a model rollback
      is an operator action. A target with no switch alerts its owning team.
start() then acts without waiting on a notification. A prompt rollback calls GitLab's
pipeline trigger API for the owning project's prompt release, and a kill sets the
target's switch through tools/ai/kill_switch.py under the canary identity.

Usage:
  canary.py images TARGET EXPECTED.json OUT.json
  canary.py act RESULTS.json [PREVIOUS.json] OUT.json
"""
import json, os, subprocess, sys, urllib.parse, urllib.request
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools', 'ai'))
import kill_switch  # noqa: E402
GITLAB = os.environ.get('CI_SERVER_URL', 'https://gitlab.kestrel.mil')


def register():
    return yaml.safe_load(open(os.path.join(HERE, 'canaries.yaml'), encoding='utf-8'))


def held(expected, detections):
    """Whether a model's detections meet a canary's recorded expectation: every expected
    class found at or above its minimum confidence."""
    found = {}
    for d in detections:
        found[d['label']] = max(found.get(d['label'], 0), d['score'])
    return all(found.get(e['label'], 0) >= e['min_score'] for e in expected)


def act(results, previous, reg, rollbacks):
    """One decision per failing canary. rollbacks maps a target to whether a prior
    certified configuration exists and whether the target was already rolled back."""
    kinds = {c['id']: (t, c['kind']) for t in reg['targets'] for c in t['canaries']}
    prior = {r['canary']: r for r in previous or []}
    out = []
    for r in results:
        t, kind = kinds[r['canary']]
        streak = 0 if r['held'] else (prior.get(r['canary'], {}).get('streak', 0) + 1)
        r['streak'] = streak
        if r['held']:
            continue
        if streak < reg['failure']['repeat']:
            out.append({'target': t['id'], 'canary': r['canary'], 'action': 'rerun'})
            continue
        action = reg['failure']['actions'][kind]
        rb = rollbacks.get(t['id']) or {}
        if action == 'rollback' and (t['rollback']['mechanism'] != 'prompt' or not rb.get('target') or rb.get('rolled_back')):
            action = 'kill'
        if action == 'kill' and not t.get('switch'):
            action = reg['failure']['kill']['no_switch']
        out.append({'target': t['id'], 'canary': r['canary'], 'action': action, 'project': t['rollback']['project'],
                    'switch': t.get('switch')})
    return out


def start(decision, reg, token, opener=urllib.request.urlopen, subscription=None, runner=subprocess.run):
    """Act on one decision: a prompt rollback through the owning project's pipeline, or a
    kill through the target's switch."""
    if decision['action'] == 'kill':
        sw = decision['switch']
        req, refusal = kill_switch.request(sw['name'], sw['value'], f"repeated canary failure {decision['canary']}",
                                           subscription or os.environ.get('ML_PROD_SUBSCRIPTION', ''))
        if refusal:
            raise RuntimeError(refusal)
        return runner(['az', 'rest', '--method', 'put', '--url', req['url'], '--body', json.dumps(req['body'])])
    if decision['action'] != 'rollback':
        return None
    form = {'token': token, 'ref': 'main',
            'variables[KESTREL_ACTION]': decision['action'], 'variables[KESTREL_TARGET]': decision['target'],
            'variables[KESTREL_CANARY]': decision['canary'], 'variables[KESTREL_REASON]': 'repeated canary failure'}
    url = f"{GITLAB}/api/v4/projects/{urllib.parse.quote(decision['project'], safe='')}/trigger/pipeline"
    req = urllib.request.Request(url, data=urllib.parse.urlencode(form).encode(), method='POST')
    return opener(req)


def infer(url, token, frame):
    body = json.dumps({'inputs': frame['inputs']}).encode()
    req = urllib.request.Request(url, data=body, method='POST', headers={
        'Content-Type': 'application/json', 'Authorization': f'Bearer {token}', 'x-kestrel-traffic': 'canary'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


if __name__ == '__main__':
    a, reg = sys.argv[1:], register()
    if len(a) == 4 and a[0] == 'images':
        expected = json.load(open(a[2], encoding='utf-8'))
        token, base = os.environ['CANARY_ACCESS_TOKEN'], os.environ['CANARY_ENDPOINT']
        rows = []
        for c in expected['canaries']:
            resp = infer(f"{base}/v2/models/{a[1]}/infer", token, c)
            dets = json.loads(resp['outputs'][0]['data'][0]) if resp.get('outputs') else []
            rows.append({'canary': c['id'], 'kind': c['kind'], 'held': held(c['expected'], dets)})
        json.dump(rows, open(a[3], 'w', encoding='utf-8'), indent=2)
        sys.exit(0 if all(r['held'] for r in rows) else 1)
    elif len(a) in (3, 4) and a[0] == 'act':
        results = json.load(open(a[1], encoding='utf-8'))
        previous = json.load(open(a[2], encoding='utf-8')) if len(a) == 4 and os.path.exists(a[2]) else []
        previous = previous.get('results', []) if isinstance(previous, dict) else previous
        rollbacks = json.loads(os.environ.get('CANARY_ROLLBACKS', '{}'))
        decisions = act(results, previous, reg, rollbacks)
        for d in decisions:
            start(d, reg, os.environ.get('CI_JOB_TOKEN', ''))
        json.dump({'results': results, 'decisions': decisions}, open(a[-1], 'w', encoding='utf-8'), indent=2)
        print('\n'.join(f"{d['target']} {d['canary']}: {d['action']}" for d in decisions) or 'every canary held')
        sys.exit(1 if any(d['action'] != 'rerun' for d in decisions) else 0)
    else:
        sys.exit(__doc__)
