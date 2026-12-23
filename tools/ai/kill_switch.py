"""Flip an AI gateway kill switch or set an agent's containment level. AI-8.14.2 and
AI-8.14.3, under AISP Section 7 and tools/ai/kill-switch.yaml.

A switch is a named value in the AI gateway: kill-<api> for a model API, kill-<principal>
for one use case's principal, and contain-<agent> for an agent's containment level. The
script builds the Azure Resource Manager request that sets one, and prints it. With
--apply it sends the request through az rest, under the operator's own PIM activation.
Before an agent is suspended, or its use case switched off, the operator names the
session snapshot agent_snapshot.py wrote, so the evidence exists before the agent stops.

Run from the repository root:
    python tools/ai/kill_switch.py NAME VALUE --reason TEXT --subscription ID [--snapshot FILE] [--apply]
It exits 0 when the request is built or sent, 1 on bad input, and 2 when it refuses.
"""
import argparse, json, os, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
API_VERSION = '2024-05-01'
ARM = 'https://management.usgovcloudapi.net'


def load():
    ks = yaml.safe_load(open(os.path.join(HERE, 'kill-switch.yaml'), encoding='utf-8'))
    gw = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'ai-gateway.yaml'), encoding='utf-8'))['gateway']
    return ks, gw


def allowed(ks):
    """Every switch name and the values it takes."""
    names = {f'kill-{a}': ('off', 'on') for a in ks['switches']['apis']}
    names.update({f'kill-{p}': ('off', 'on') for p in ks['switches']['principals']})
    levels = tuple(lv['level'] for lv in ks['containment']['levels'])
    names.update({f'contain-{a}': levels for a in ks['containment']['agents']})
    return names


def request(name, value, reason, subscription, snapshot=None, ks=None, gw=None):
    if ks is None or gw is None:
        ks, gw = load()
    names = allowed(ks)
    if name not in names:
        raise ValueError(f'{name} is not a switch in kill-switch.yaml')
    if value not in names[name]:
        raise ValueError(f"{name} takes {', '.join(names[name])}, not {value}")
    if not reason.strip():
        raise ValueError('every flip records its reason')
    agent = name.split('-', 1)[1]
    stops_agent = agent in ks['containment']['agents'] and (
        (name.startswith('contain-') and value in ks['containment']['snapshot']['before']) or
        (name.startswith('kill-') and value == 'on'))
    if stops_agent and not (snapshot and os.path.isfile(snapshot)):
        return None, f'{agent} stops with this flip, so its session snapshot comes first'
    url = (f"{ARM}/subscriptions/{subscription}/resourceGroups/rg-ml-prod-ai-gateway/providers/"
           f"Microsoft.ApiManagement/service/{gw['name']}/namedValues/{name}?api-version={API_VERSION}")
    body = {'properties': {'displayName': name, 'value': value, 'secret': False, 'tags': ['kill-switch']}}
    return {'method': 'PUT', 'url': url, 'body': body, 'reason': reason, 'snapshot': snapshot}, None


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('value')
    ap.add_argument('--reason', required=True)
    ap.add_argument('--subscription', required=True)
    ap.add_argument('--snapshot')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args(argv)
    try:
        req, refusal = request(a.name, a.value, a.reason, a.subscription, a.snapshot)
    except ValueError as e:
        print(e)
        return 1
    if refusal:
        print(f'refused: {refusal}')
        return 2
    print(json.dumps(req, indent=2))
    if a.apply:
        r = subprocess.run(['az', 'rest', '--method', 'put', '--url', req['url'], '--body', json.dumps(req['body'])])
        return 0 if r.returncode == 0 else 1
    print('dry run: nothing was sent. Rerun with --apply to set the switch.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
