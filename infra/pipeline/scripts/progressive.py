"""Widen a canary release step by step, and abort it on a failed criterion. AP-4.6.2,
under ASP Section 5.

The progressive deployment job runs this on the protected release runner after the
canary is deployed beside the fielded release. For each step in
infra/pipeline/progressive.yaml it sets the mesh's weights, waits out the bake time,
reads the window's counts from Splunk, and decides with judge():

  advance   every criterion holds over enough canary requests
  rebake    too few canary requests to judge, and a thin window is still allowed
  abort     a criterion failed, or a second thin window

An abort returns the weight to the fielded release and scales the canary to zero, the
reversal a rollback also makes. The job fails, so the release never reaches full traffic,
and the failed criterion is printed for the change record.

Counts are a dict of criterion ID to (canary_events, fielded_events), with the request
totals under 'requests'. A count criterion's fielded value is ignored.

Run in the job:
  python3.12 progressive.py --namespace NS --service SVC --canary SUBSET --fielded SUBSET --release TAG
with SPLUNK_URL and SPLUNK_TOKEN set, and kubectl configured for the spoke.
"""
import argparse, json, os, subprocess, sys, time, urllib.parse, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(os.path.dirname(HERE), 'progressive.yaml')


def load(path=CONFIG):
    return yaml.safe_load(open(path, encoding='utf-8'))


def active(cfg, phase):
    return [c for c in cfg['criteria'] if c.get('from_phase', 0) <= phase]


def judge(cfg, counts, thin_so_far, phase=2):
    """advance, rebake, or abort for one window, and the criteria that failed."""
    canary_n, fielded_n = counts['requests']
    if canary_n < cfg['minimum_requests']:
        if thin_so_far < cfg['thin_windows_allowed']:
            return 'rebake', []
        return 'abort', ['too few canary requests to judge the release']
    failed = []
    for c in active(cfg, phase):
        ce, fe = counts.get(c['id'], (0, 0))
        if c.get('count'):
            if ce > 0:
                failed.append(f"{c['id']}: {ce} events")
            continue
        cr = ce / canary_n
        fr = fe / fielded_n if fielded_n else 0
        if cr > c['floor'] and cr > fr * c['ratio']:
            failed.append(f"{c['id']}: canary rate {cr:.3f} against fielded {fr:.3f}")
    return ('abort', failed) if failed else ('advance', [])


def rollout(cfg, set_weight, wait, read, abort, phase=2):
    """Run every step, and return (outcome, failed criteria)."""
    for step in cfg['steps']:
        set_weight(step['weight'])
        if step['weight'] == 100:
            return 'promoted', []
        thin = 0
        while True:
            wait(step['bake_minutes'])
            verdict, failed = judge(cfg, read(step['bake_minutes']), thin, phase)
            if verdict == 'rebake':
                thin += 1
                continue
            break
        if verdict == 'abort':
            abort()
            return 'aborted', failed
    return 'promoted', []


def splunk_counts(minutes, release, ids):
    """The window's counts for the canary release and the fielded release, from Splunk."""
    q = (f'search earliest=-{minutes}m ((index=k8s ContainerName="istio-proxy") OR (index=app sourcetype="kestrel:app")) '
         '| eval side=if(release="' + release + '" OR version="' + release + '", "canary", "fielded") '
         '| eval c_requests=if(ContainerName="istio-proxy", 1, 0), c_authentication_failures=if(response_code=401, 1, 0), '
         'c_authorization_denials=if(response_code=403 OR decision="deny", 1, 0), '
         'c_authorization_grants_to_denied_roles=if(decision="allow" AND role_granted="false", 1, 0), '
         'c_runtime_protection_events=if(isnotnull(contrast_rule), 1, 0), c_server_errors=if(response_code>=500, 1, 0), '
         'c_error_signatures=if(isnotnull(error_signature), 1, 0) | stats sum(c_*) AS * BY side')
    req = urllib.request.Request(f"{os.environ['SPLUNK_URL']}/services/search/jobs/export",
                                 data=urllib.parse.urlencode({'search': q, 'output_mode': 'json'}).encode(),
                                 headers={'Authorization': f"Bearer {os.environ['SPLUNK_TOKEN']}"})
    rows = {}
    with urllib.request.urlopen(req, timeout=300) as r:
        for line in r.read().decode().splitlines():
            res = (json.loads(line) if line.strip() else {}).get('result')
            if res:
                rows[res['side']] = res
    get = lambda side, k: int(float((rows.get(side) or {}).get(k.replace('-', '_'), 0)))
    return {k: (get('canary', k), get('fielded', k)) for k in ['requests'] + ids}


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ('namespace', 'service', 'canary', 'fielded', 'release'):
        ap.add_argument(f'--{k}', required=True)
    ap.add_argument('--phase', type=int, default=2)
    a = ap.parse_args(argv)
    cfg = load()

    def set_weight(w):
        patch = {'spec': {'http': [{'route': [
            {'destination': {'host': a.service, 'subset': a.fielded}, 'weight': 100 - w},
            {'destination': {'host': a.service, 'subset': a.canary}, 'weight': w}]}]}}
        subprocess.run(['kubectl', '-n', a.namespace, 'patch', 'virtualservice', a.service, '--type', 'merge', '-p', json.dumps(patch)], check=True)
        print(f'canary {a.release} at {w} percent')

    def abort():
        set_weight(0)
        subprocess.run(['kubectl', '-n', a.namespace, 'scale', 'deployment', f'{a.service}-{a.canary}', '--replicas', '0'], check=True)

    ids = [c['id'] for c in active(cfg, a.phase)]
    outcome, failed = rollout(cfg, set_weight, lambda m: time.sleep(m * 60), lambda m: splunk_counts(m, a.release, ids), abort, a.phase)
    for f in failed:
        print(f'ABORT   {f}')
    print(f'{a.release}: {outcome}')
    return 0 if outcome == 'promoted' else 1


if __name__ == '__main__':
    sys.exit(main())
