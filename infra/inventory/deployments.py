"""Collect what each production cluster runs and compare it with the authorized record.
AP-5.5.1 and AP-5.5.2.

The runtime audit job runs this daily on each cluster's export from
infra/pipeline/scripts/runtime_export.py, against the Assets export of the application
records. It reads the platform's own state, not the pipeline's record of what it
deployed, and writes three outputs:

  --observed   one row per running application container: record, spoke, namespace,
               workload, image, digest, and version (AP-5.5.1)
  --assets     the observed attributes to write to each record, held beside the
               authorized ones: observed_version, observed_image, observed_environment,
               and observed_at
  --findings   each drift finding with its class and route (AP-5.5.2)

Drift classes, under infra/inventory/deployments.yaml:
  unauthorized-version  a record's workload runs a digest or version it was not
                        certified at, which routes to incident handling
  unrecorded            a workload namespace with no application record, routed the same way
  wrong-environment     an authorized version running in a spoke its record does not name
  missing               a fielded record expected in this spoke with nothing running

A finding is never closed by changing the authorized record to match. It exits 1 when
any finding remains, so Splunk raises the job (infra/splunk/detections/runtime-audit.yaml).

  python deployments.py EXPORT_DIR APPLICATIONS.yaml --observed o.json --assets a.json --findings f.json
         [--as-of DATE] [--write assets]
  python deployments.py check
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = yaml.safe_load(open(os.path.join(HERE, 'deployments.yaml'), encoding='utf-8'))


def tag(image):
    name = (image or '').split('@')[0]
    last = name.rsplit('/', 1)[-1]
    return last.rsplit(':', 1)[1] if ':' in last else None


def repo(ref):
    """An image reference without its tag or digest."""
    name = (ref or '').split('@')[0]
    head, _, last = name.rpartition('/')
    return f"{head}/{last.split(':')[0]}" if head else last.split(':')[0]


def owner(pod):
    meta = pod['metadata']
    refs = meta.get('ownerReferences') or []
    if not refs:
        return f"Pod/{meta['name']}"
    ref, h = refs[0], (meta.get('labels') or {}).get('pod-template-hash')
    if ref['kind'] == 'ReplicaSet' and h and ref['name'].endswith('-' + h):
        return f"Deployment/{ref['name'][:-len(h) - 1]}"
    return f"{ref['kind']}/{ref['name']}"


def collect(pods, namespaces, spoke, records, today):
    labels = {n['metadata']['name']: (n['metadata'].get('labels') or {}) for n in namespaces}
    rows = []
    for p in pods:
        ns = p['metadata']['namespace']
        if ns in CFG['platform_namespaces']:
            continue
        app = labels.get(ns, {}).get('kestrel.mil/app', ns)
        key = CFG['aliases'].get(app, app)
        ver_label = (p['metadata'].get('labels') or {}).get('app.kubernetes.io/version')
        for cs in (p.get('status') or {}).get('containerStatuses') or []:
            if cs['name'] in CFG['ignore_containers']:
                continue
            image_id = cs.get('imageID', '').split('://')[-1]
            rows.append({'record': key if key in records else None, 'label': app, 'spoke': spoke, 'namespace': ns,
                         'workload': owner(p), 'container': cs['name'], 'image': cs.get('image'),
                         'digest': image_id.partition('@')[2] or None, 'version': ver_label or tag(cs.get('image')),
                         'observed_at': str(today)})
    return rows


def drift(rows, spoke, records):
    found = []
    by_record = {}
    for r in rows:
        by_record.setdefault(r['record'], []).append(r)
    for r in by_record.pop(None, []):
        found.append({'class': 'unrecorded', 'spoke': spoke, 'namespace': r['namespace'], 'workload': r['workload'],
                      'detail': f"{r['label']} has no application record, yet runs {r['image']}"})
    for key, rec in records.items():
        if rec.get('lifecycle') != 'fielded':
            running = by_record.get(key, [])
            for r in running[:1]:
                found.append({'class': 'unauthorized-version', 'spoke': spoke, 'namespace': r['namespace'], 'workload': r['workload'],
                              'record': rec['assets'], 'detail': f"{key} is {rec.get('lifecycle')}, so nothing of it is certified to run"})
            continue
        if rec.get('origin') == 'first-party':
            where = [rec.get('environment')] if rec.get('environment') else []
        else:
            where = CFG['third_party'].get(key, [])
        running = by_record.get(key, [])
        if not running:
            if spoke in where:
                found.append({'class': 'missing', 'spoke': spoke, 'record': rec['assets'],
                              'detail': f"{key} is fielded in {spoke} but nothing of it is running"})
            continue
        for r in running:
            if rec.get('origin') == 'first-party':
                if repo(r['image']) != repo(rec['image']):
                    continue
                ok = r['digest'] == rec['image'].partition('@')[2]
                want = rec['image'].partition('@')[2]
            else:
                ok = str(r['version'] or '').startswith(str(rec.get('version')))
                want = rec.get('version')
            if not ok:
                found.append({'class': 'unauthorized-version', 'spoke': spoke, 'namespace': r['namespace'], 'workload': r['workload'],
                              'record': rec['assets'], 'detail': f"runs {r['digest'] or r['version']}, certified at {want}"})
            elif spoke not in where:
                found.append({'class': 'wrong-environment', 'spoke': spoke, 'namespace': r['namespace'], 'workload': r['workload'],
                              'record': rec['assets'], 'detail': f"an authorized version runs here, but the record places it in {', '.join(where) or 'no spoke'}"})
    for f in found:
        f['route'] = CFG['routes'][f['class']]
    return found


def assets_updates(rows, records):
    out = {}
    for r in rows:
        if r['record'] is None:
            continue
        u = out.setdefault(records[r['record']]['assets'], {'observed_version': set(), 'observed_image': set(),
                                                              'observed_environment': set(), 'observed_at': r['observed_at']})
        u['observed_version'].add(str(r['version']))
        u['observed_image'].add(f"{repo(r['image'])}@{r['digest']}")
        u['observed_environment'].add(r['spoke'])
    return {k: {f: sorted(v) if isinstance(v, set) else v for f, v in u.items()} for k, u in out.items()}


def check(cfg=CFG, root=os.path.dirname(os.path.dirname(HERE))):
    """deployments.yaml must name real records, every production cluster, and every class's route."""
    apps = yaml.safe_load(open(os.path.join(HERE, 'applications.yaml'), encoding='utf-8'))['applications']
    errors = []
    for label, key in cfg['aliases'].items():
        if key not in apps:
            errors.append(f'aliases: {label} names {key}, which has no application record')
    for key in cfg['third_party']:
        if apps.get(key, {}).get('origin') != 'third-party':
            errors.append(f'third_party: {key} is not a third-party application record')
    tfvars = os.path.join(root, 'infra', 'landing-zone', 'spokes')
    prod = sorted(f[:-7] for f in os.listdir(tfvars) if f.endswith('-prod.tfvars')
                  and 'clusters' in open(os.path.join(tfvars, f), encoding='utf-8').read())
    if sorted(cfg['targets']) != prod:
        errors.append(f"targets: must be every production spoke with a cluster, {prod}")
    for c in ('unauthorized-version', 'unrecorded', 'wrong-environment', 'missing'):
        if c not in cfg['routes']:
            errors.append(f'routes: {c} has no route')
    if 'IRP' not in cfg['routes'].get('unauthorized-version', ''):
        errors.append('routes: an unauthorized version goes to incident handling under the IRP')
    return errors


def write_assets(updates):
    """Write each record's observed attributes to Assets, beside the authorized ones.

    It uses the release registration's Assets calls and token, and writes only the
    observed_ attributes, so the authorized record is never changed here. The attribute
    names are confirmed on the instance with the release attributes [CONFIRM].
    """
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pipeline', 'scripts'))
    import register_release as rr
    base, token = os.environ['JIRA_URL'].rstrip('/'), os.environ['JIRA_TOKEN']
    for key, attrs in updates.items():
        if set(attrs) - {'observed_version', 'observed_image', 'observed_environment', 'observed_at'}:
            raise ValueError(f'{key}: only observed attributes may be written')
        obj = rr._call('GET', f'{base}/rest/assets/1.0/object/{key}', token)
        type_id = obj['objectType']['id']
        ids = {a['name']: a['id'] for a in rr._call('GET', f'{base}/rest/assets/1.0/objecttype/{type_id}/attributes', token)}
        body = [{'objectTypeAttributeId': ids[k], 'objectAttributeValues': [{'value': ', '.join(v) if isinstance(v, list) else v}]}
                for k, v in attrs.items()]
        rr._call('PUT', f"{base}/rest/assets/1.0/object/{obj['id']}", token, {'objectTypeId': type_id, 'attributes': body})


def main(argv):
    if argv[:1] == ['check']:
        errors = check()
        if errors:
            sys.exit('\n'.join(errors))
        print(f"deployment inventory covers {len(CFG['targets'])} production clusters, with every alias and route valid")
        return
    if len(argv) < 2:
        sys.exit(__doc__)
    exp, apps = argv[0], argv[1]
    opts = dict(zip(argv[2::2], argv[3::2]))
    today = dt.date.fromisoformat(opts.get('--as-of', str(dt.date.today())))
    pods = json.load(open(os.path.join(exp, 'pods.json'), encoding='utf-8'))
    spoke = pods['spoke']
    nss = json.load(open(os.path.join(exp, 'namespaces.json'), encoding='utf-8'))['items']
    records = yaml.safe_load(open(apps, encoding='utf-8'))['applications']
    rows = collect(pods['items'], nss, spoke, records, today)
    found = drift(rows, spoke, records)
    updates = assets_updates(rows, records)
    for k, body in (('--observed', rows), ('--assets', updates), ('--findings', found)):
        if k in opts:
            json.dump(body, open(opts[k], 'w', encoding='utf-8'), indent=1)
    if opts.get('--write') == 'assets':
        write_assets(updates)
    for f in found:
        print(f"{f['class']}: {f.get('namespace', '-')}/{f.get('workload', '-')}: {f['detail']}")
    print(f'{spoke}: {len(rows)} application containers observed, {len(found)} drift findings')
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
