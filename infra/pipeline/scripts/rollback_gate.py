"""Decide whether a fielded application may roll back to a prior release. AP-4.6.1, under
ASP Section 5.

The rollback job runs this on the protected release runner after it has verified the
target release's bundle signature and members and its image's signature, provenance, and
SBOM with Cosign. A rollback is a deployment, so the target must still meet what the
deployment gate would require of it today. It may proceed only when all of these hold:

  1. The target is a certified release of the application, by its digest's kestrel.app
     and kestrel.certified properties in Artifactory, and is not the fielded release.
     Clearing kestrel.certified revokes a release, so a revoked release never returns.
  2. The signature, provenance, and SBOM statements Cosign wrote name the target's digest.
  3. The target's own decision record proceeded at its release.
  4. The findings that record counted, judged again under today's release risk model,
     neither block nor pass the threshold. If they do, an override in
     infra/policy/release-risk/overrides.yaml naming the target release and each finding
     applies, while its acceptance is in force, as at the gate. An override the target
     carried at release must still be in force, for the same reason.

The decision is written to --out, which the job keeps with the rollback's change record.

Usage: rollback_gate.py --app ASSETS_KEY --project PATH --target TAG --image REF
                        --items AQL.json --apps APPLICATIONS.yaml --decision FILE
                        [--evidence-dir DIR] [--today DATE|clock] [--root DIR] --out FILE
Exits 0 when the rollback may proceed and 1 when it is refused.
"""
import argparse, datetime as dt, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'artifactory'))
from release_gate import day, evidence_problems  # noqa: E402


def rejudge(record, model):
    """Today's blocking findings and score for the findings a decision record counted."""
    dq = model['disqualifying']
    found = (record.get('blocking') or []) + (record.get('scored') or [])
    blocking = [f for f in found if (f['severity'] == 'Critical' and f['input'] in dq['critical_from'])
                or (f['severity'] == 'High' and f['input'] in dq['high_from'])]
    scored = [f for f in found if f not in blocking and f['severity'] in model['points']]
    score = sum(model['points'][f['severity']] for f in scored) * (2 if record.get('doubled') else 1)
    return blocking, scored, score


def decide(a, items, apps, record, model, overrides, in_force):
    """The rollback decision, as (proceed, reasons, carried findings, override applied)."""
    reasons = []
    digest = a['image'].split('@', 1)[1] if '@' in a['image'] else ''
    rec = apps.get(a['app']) or next((r for r in apps.values() if r.get('assets') == a['app']), None)
    certified = [i for i in items if i['digest'] == digest and i['props'].get('kestrel.certified')
                 and i['props'].get('kestrel.app') in (a['app'], (rec or {}).get('assets'))]
    if not certified:
        reasons.append(f'{digest} is not a certified release of {a["app"]}, or its certification was revoked')
    if rec and str(rec.get('image', '')).endswith(digest):
        reasons.append(f'{a["target"]} is the fielded release, so there is nothing to roll back to')
    reasons += [f'evidence {p}' for p in a['evidence']]
    if record.get('release') != a['target'] or record.get('project') != a['project']:
        reasons.append(f"the decision record is for {record.get('project')}@{record.get('release')}, not {a['project']}@{a['target']}")
    if not str(record.get('decision', '')).startswith('proceed'):
        reasons.append(f"the target's own release decision was {record.get('decision')}")
    if record.get('never_overridden'):
        reasons.append('the target carried a condition no override may cover')
    blocking, scored, score = rejudge(record, model)
    carried = [f['key'] for f in blocking]
    if score > model['threshold']:
        carried += [f['key'] for f in scored]
    if record.get('override') and in_force(record['override']['acceptance']) is None:
        reasons.append(f"the acceptance {record['override']['acceptance']} the target released under is no longer in force")
    applied = None
    if carried:
        for o in overrides:
            if o.get('project') != a['project'] or o.get('release') != a['target']:
                continue
            if in_force(o.get('acceptance')) is not None and not set(carried) - set(o.get('findings') or []):
                applied = o['id']
        if not applied:
            reasons.append(f"under today's model the target carries {', '.join(sorted(carried))} with no override in force")
    return not reasons, reasons, carried, applied


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ('app', 'project', 'target', 'image', 'items', 'apps', 'decision', 'out'):
        ap.add_argument(f'--{k}', required=True)
    ap.add_argument('--evidence-dir', default='.')
    ap.add_argument('--today', default=dt.date.today().isoformat())
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    today = day(a.today, a.root)
    pol = os.path.join(a.root, 'infra', 'policy', 'release-risk')
    model = yaml.safe_load(open(os.path.join(pol, 'model.yaml'), encoding='utf-8'))
    overrides = yaml.safe_load(open(os.path.join(pol, 'overrides.yaml'), encoding='utf-8')).get('overrides') or []
    import registry_hygiene
    items = registry_hygiene.items_from_aql(json.load(open(a.items, encoding='utf-8')))
    apps = yaml.safe_load(open(a.apps, encoding='utf-8'))['applications']
    record = json.load(open(a.decision, encoding='utf-8'))
    digest = a.image.split('@', 1)[1] if '@' in a.image else ''
    sys.path.insert(0, os.path.join(a.root, 'tools', 'risk'))
    import acceptances
    in_force = lambda acc: acceptances.in_force(acc, today, os.path.join(a.root, 'tools', 'risk', 'acceptances.yaml'))
    args = {'app': a.app, 'project': a.project, 'target': a.target, 'image': a.image,
            'evidence': evidence_problems(model, a.evidence_dir, digest)}
    ok, reasons, carried, applied = decide(args, items, apps, record, model, overrides, in_force)
    out = {'project': a.project, 'application': a.app, 'target': a.target, 'image': a.image, 'date': str(today),
           'model': model['version'], 'carried': carried, 'override': applied, 'reasons': reasons,
           'decision': 'proceed' if ok else 'refuse'}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, 'w', encoding='utf-8'), indent=1)
    for r in reasons:
        print(f'REFUSE  {r}')
    print(f"{a.project} rollback to {a.target}: {out['decision']}")
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
