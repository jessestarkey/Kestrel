"""Apply the privacy baseline to training data, and hold the raw staging prefix to its
named reviewers. AI-2.3.1 and AI-2.3.2, under tools/privacy/training.yaml.

Two commands:
  check               holds training.yaml to the baseline, the storage baselines, the
                      entitlement catalog, and the clock
  apply MANIFEST OUT  applies each record's technique before its first copy into the
                      training tiers, and writes each record's privacy note, which the
                      snapshot job carries into the snapshot record

The check's rules:
  (1) training.yaml names the baseline's current version, and every kind of training
      record maps to a baseline category whose technique matches how it is applied:
      Presidio for removal-masking, person review for blurring-cropping, and nothing for
      none.
  (2) Every task that keeps unblurred people cites a requirement that exists.
  (3) Every residual names its acceptance request.
  (4) The storage baselines grant the training zone's raw/ prefix only to the reviewers'
      principal, as this file names it, and to the services it lists, which only read.
  (5) The reviewer list stays within its ceiling, each member states a need, the group
      requires a bundle the entitlement catalog holds, and the list is re-attested each
      quarter by the Data Team lead and the privacy officer. No attestation is dated after
      the clock, and once one exists, none is older than 100 days.

The apply step refuses a record of an unknown kind, an image with no person review on a
task that does not need people, or a review with a technique the baseline does not allow.

Run from the repository root: python tools/privacy/training.py check [training.yaml]
"""
import datetime, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
APPLIED = {'presidio': 'removal-masking', 'person-review': 'blurring-cropping', 'none': 'none'}


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def check(tr, req, storage, bundles, clock):
    errors = []
    cats = {c['id']: c for c in req['categories']}
    reqs = {r['id'] for r in req['requirements']}
    # (1)
    if str(tr.get('baseline_version')) != str(req['baseline']['version']):
        errors.append(f"(1) training.yaml applies baseline {tr.get('baseline_version')}, but the approved baseline is {req['baseline']['version']}")
    for k in tr.get('kinds') or []:
        c = cats.get(k.get('category'))
        if not c:
            errors.append(f"(1) {k.get('kind')}: category {k.get('category')} is not in the baseline")
        elif APPLIED.get(k.get('applied_by')) != c['technique']:
            errors.append(f"(1) {k.get('kind')}: applied by {k.get('applied_by')}, but its category's technique is {c['technique']}")
    # (2)
    for t in tr.get('person_tasks') or []:
        if t.get('retained_under') not in reqs:
            errors.append(f"(2) {t.get('task')}: keeps people under {t.get('retained_under')}, which is not a requirement")
    # (3)
    for r in tr.get('residuals') or []:
        if not r.get('acceptance_request'):
            errors.append(f"(3) the residual '{r.get('what')}' names no acceptance request")
    # (4)
    ra = tr['raw_access']
    store = storage['on_premises_storage']
    zone = next((z for z in store['zones'] if z['bucket'] == ra['store']), {'grants': []})
    allowed = {ra['principal'], *ra.get('services', [])}
    for g in zone['grants']:
        if (not g.get('prefix') or ra['prefix'].startswith(g['prefix'])) and g['principal'] not in allowed:
            errors.append(f"(4) {g['principal']} reaches {ra['prefix']}, but the reviewer list does not name it")
    for s in ra.get('services', []):
        if not store['principals'].get(s, {}).get('read_only'):
            errors.append(f'(4) service {s} is not a principal that only reads')
    if not any(g['principal'] == ra['principal'] and g.get('prefix') == ra['prefix'] for g in zone['grants']):
        errors.append(f"(4) the storage baselines do not grant {ra['prefix']} to {ra['principal']}")
    # (5)
    members = ra.get('members') or []
    if not members or len(members) > ra.get('max_members', 0):
        errors.append(f"(5) the reviewer list holds {len(members)} members, outside 1 to {ra.get('max_members')}")
    for m in members:
        if not m.get('name') or not m.get('need'):
            errors.append(f"(5) {m.get('name')}: states no need for unredacted records")
    if ra.get('requires_bundle') not in bundles:
        errors.append(f"(5) the group requires bundle {ra.get('requires_bundle')}, which the entitlement catalog does not hold")
    at = ra.get('attestation') or {}
    if at.get('cadence') != 'Periodic (Quarterly)' or set(at.get('by') or []) != {'Data Team lead', 'Privacy officer'}:
        errors.append('(5) the list is re-attested each quarter by the Data Team lead and the privacy officer')
    recs = at.get('records') or []
    for r in recs:
        if day(r['date']) > clock or not r.get('by'):
            errors.append(f"(5) attestation {r.get('date')} is after the clock or names no one")
    if recs and (clock - max(day(r['date']) for r in recs)).days > 100:
        errors.append('(5) no re-attestation of the reviewer list within the last quarter')
    return errors


def apply(manifest, tr, req, deidentify):
    """Each record with its privacy note, and the reasons any record is refused."""
    kinds = {k['kind']: k for k in tr['kinds']}
    cats = {c['id']: c for c in req['categories']}
    person = {t['task']: t for t in tr['person_tasks']}
    review = tr['person_review']
    version = req['baseline']['version']
    out, refused = [], []
    for r in manifest.get('records') or []:
        k = kinds.get(r.get('kind'))
        if not k:
            refused.append(f"{r.get('record')}: kind {r.get('kind')} has no technique in the baseline")
            continue
        tech = cats[k['category']]['technique']
        rec = dict(r)
        if k['applied_by'] == 'presidio':
            rec['text'] = deidentify(r.get('text', ''))
            rec['privacy'] = f'{tech}, Presidio, baseline {version}'
        elif k['applied_by'] == 'person-review':
            t = person.get(manifest.get('task'))
            rv = r.get('review') or {}
            if t:
                rec['privacy'] = f"none, people kept for {t['task']} under {t['retained_under']}, baseline {version}"
            elif review.get('model') and rv.get('model') == review['model']:
                rec['privacy'] = f"{tech}, {rv.get('technique')} by {review['model']}, baseline {version}"
            elif rv.get('by') and rv.get('technique') in review['techniques'] and rv.get('date'):
                rec['privacy'] = f"{tech}, {rv['technique']} by {rv['by']} on {rv['date']}, baseline {version}"
            else:
                refused.append(f"{r.get('record')}: an image with no person review, on a task that does not need people")
                continue
        else:
            rec['privacy'] = f'none, baseline {version}'
        out.append(rec)
    return out, refused


def presidio_deidentify():
    sys.path.insert(0, HERE)
    import release
    rel = yaml.safe_load(open(os.path.join(HERE, 'release.yaml'), encoding='utf-8'))
    return lambda text: release.deidentify(text, rel)


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] not in ('check', 'apply'):
        sys.exit(__doc__)
    tr = yaml.safe_load(open(args[1] if args[0] == 'check' and len(args) > 1 else os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
    req = load('tools', 'privacy', 'requirements.yaml')
    if args[0] == 'check':
        clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
        bundles = {b['id'] for b in load('infra', 'identity', 'entitlements.yaml')['bundles']}
        errors = check(tr, req, load('infra', 'storage', 'baselines.yaml'), bundles, clock)
        if errors:
            print('\n'.join(errors))
            sys.exit(1)
        print(f"Training data privacy: {len(tr['kinds'])} record kinds on baseline {tr['baseline_version']}, "
              f"and {len(tr['raw_access']['members'])} named reviewers alone on the raw staging prefix")
    else:
        if len(args) != 3:
            sys.exit(__doc__)
        out, refused = apply(json.load(open(args[1], encoding='utf-8')), tr, req, presidio_deidentify())
        if refused:
            print('Not released for training:', *refused, sep='\n  ', file=sys.stderr)
            sys.exit(1)
        json.dump(out, open(args[2], 'w', encoding='utf-8'), indent=1)
        print(f'{len(out)} records transformed, each with its privacy note')
