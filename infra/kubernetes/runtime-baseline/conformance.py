"""Decide a release's conformance to the runtime baseline before Certification to Field. AP-4.4.2.

Combines the two halves of the stage check into one result per baseline setting:

  - Conftest's JSON output from infra/policy/runtime-baseline over the release as
    composed for stage, after every overlay, beside its copy of the baseline. Each
    message starts with the setting it breaks.
  - probe.py's result for the settings only the running release can show.

The rules:
  (1) Every stage setting in baseline.yaml has an evaluator here, either the policy or
      the probe, and every evaluator names a stage setting. check.py holds this table to
      the baseline, so a new stage setting cannot go unchecked.
  (2) A setting that failed passes only under an unexpired runtime waiver in the
      hardening waiver register, for this project, naming that setting.
  (3) A setting the probe could not evaluate fails the release. It is never counted as
      passing.
  (4) Admission settings are reported as enforced at admission, since the policy gate and
      every cluster refuse a manifest that breaks them.

The result is written to --out, which the release gate's bundle carries. Exits 1 when
any setting fails without a waiver or was not evaluated.

Usage: conformance.py --project PATH --conftest conftest.json --probe probe.json --out result.json [--today DATE|clock]
"""
import argparse, datetime as dt, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

# (1) What evaluates each stage setting.
EVALUATORS = {
    'RB-01': 'policy', 'RB-02': 'policy', 'RB-03': 'policy', 'RB-10': 'policy',
    'RB-11': 'probe', 'RB-12': 'probe', 'RB-13': 'probe', 'RB-14': 'probe',
    'RB-15': 'probe', 'RB-16': 'probe', 'RB-17': 'probe',
}


def day(value, root=ROOT):
    if value == 'clock':
        value = json.load(open(os.path.join(root, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    return dt.date.fromisoformat(str(value))


def policy_failures(conftest):
    """Each failure message from conftest's JSON output, by the setting it names."""
    out, other = {}, []
    for res in conftest:
        for f in res.get('failures') or []:
            m = re.match(r'(RB-\d+): (.*)', f.get('msg', ''))
            if m:
                out.setdefault(m[1], []).append(m[2])
            else:
                other.append(f.get('msg', ''))
    return out, other


def decide(baseline, conftest, probe, waivers, project, today):
    failures, other = policy_failures(conftest)
    live = {}
    for w in waivers:
        if w.get('kind') == 'runtime' and w.get('project') == project and day(w['expires']) >= today:
            for r in w.get('rules') or []:
                live[r] = w['id']
    settings, blocking = {}, []
    for s in baseline['settings']:
        sid, kind = s['id'], s['enforced_by']['kind']
        if kind == 'admission':
            settings[sid] = {'status': 'admission', 'detail': f"refused at admission by {s['enforced_by']['rule']}"}
            continue
        how = EVALUATORS.get(sid)
        if how == 'policy':
            msgs = failures.get(sid, [])
            r = {'status': 'fail', 'detail': '; '.join(msgs)} if msgs else {'status': 'pass', 'detail': 'composed manifests conform'}
        elif how == 'probe':
            r = dict(probe.get(sid) or {'status': 'not-evaluated', 'detail': 'the probe reported nothing'})
        else:
            r = {'status': 'not-evaluated', 'detail': 'no evaluator for this setting'}
        if r['status'] == 'fail' and sid in live:
            r = {'status': 'waived', 'detail': r['detail'], 'waiver': live[sid]}
        if r['status'] in ('fail', 'not-evaluated'):
            blocking.append(sid)
        settings[sid] = r
    if other:
        blocking.append('release')
        settings['release'] = {'status': 'fail', 'detail': '; '.join(other)}
    return {'project': project, 'date': str(today), 'baseline': baseline['version'], 'settings': settings,
            'blocking': blocking, 'decision': 'block' if blocking else 'conforms'}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--conftest', required=True)
    ap.add_argument('--probe', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--today', default=dt.date.today().isoformat())
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    baseline = yaml.safe_load(open(os.path.join(a.root, 'infra', 'kubernetes', 'runtime-baseline', 'baseline.yaml'), encoding='utf-8'))
    waivers = yaml.safe_load(open(os.path.join(a.root, 'infra', 'policy', 'hardening', 'waivers.yaml'), encoding='utf-8')).get('waivers') or []
    out = decide(baseline, json.load(open(a.conftest, encoding='utf-8')), json.load(open(a.probe, encoding='utf-8')),
                 waivers, a.project, day(a.today, a.root))
    json.dump(out, open(a.out, 'w', encoding='utf-8'), indent=1)
    for sid, r in out['settings'].items():
        print(f"{sid:7} {r['status']:13} {r['detail']}")
    print(f"{a.project}: runtime baseline {out['baseline']}, decision {out['decision']}")
    return 1 if out['blocking'] else 0


if __name__ == '__main__':
    sys.exit(main())
