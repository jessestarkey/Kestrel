"""Plan registry cleanup and report retention compliance. AP-5.4.1 and AP-5.4.2, under
ASP Section 5.

The registry hygiene job runs this each Sunday, and on the first of each month with
--report. It reads the retention rules in infra/artifactory/repositories.yaml and two
inputs:

  --items      the platform repository's tag manifests, the raw result of the AQL query
               the job runs, with each manifest's sha256 checksum (the image digest) and
               its properties. The release registration job sets kestrel.app and
               kestrel.certified on every certified release, and the IL6 staging step
               sets kestrel.il6-baseline on every release it baselines.
  --apps       the Assets export of the application records, holding each fielded
               release's digest and the observed_image values the deployment inventory
               writes from every production cluster

References come before age. An image is kept while it is running, fielded, one of the
rollback_depth certified releases before the fielded one, or an IL6 baseline, whatever
its age. Anything else older than its class's window is planned for deletion, together
with Cosign's signature, attestation, and SBOM tags for its digest.

The report lists, per image repository, what is held past its window and why, any
application with fewer rollback targets in the registry than the minimum depth, any
fielded release missing from the registry, and what this period deleted.

  python registry_hygiene.py --items aql.json --apps applications.yaml --plan plan.json
         [--report report.md --deleted deleted.json] [--as-of DATE]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
COSIGN = re.compile(r'^sha256-([0-9a-f]{64})\.(sig|att|sbom)$')


def rules():
    return yaml.safe_load(open(os.path.join(HERE, 'repositories.yaml'), encoding='utf-8'))['retention']


def items_from_aql(results):
    """Each tag manifest as {path, created, digest, props}."""
    out = []
    for r in results:
        props = {p['key']: p.get('value') for p in r.get('properties') or []}
        out.append({'path': r['path'], 'created': r['created'], 'digest': f"sha256:{r['sha256']}", 'props': props})
    return out


def releases_from(items):
    """Every certified release and IL6 baseline, from the properties on its manifest."""
    rel = [{'app': i['props']['kestrel.app'], 'image': f"x@{i['digest']}", 'certified': i['props']['kestrel.certified']}
           for i in items if i.get('props', {}).get('kestrel.app') and i['props'].get('kestrel.certified')]
    il6 = [i['digest'] for i in items if str(i.get('props', {}).get('kestrel.il6-baseline')).lower() == 'true']
    return rel, il6


def digest_of(ref):
    return (ref or '').partition('@')[2] or None


def protected(apps, releases, observed, il6, depth):
    """Each protected digest and the reason it is kept."""
    keep = {}
    for d in il6:
        keep.setdefault(d, 'il6-baseline')
    for r in observed:
        if r.get('digest'):
            keep.setdefault(r['digest'], 'running')
    for rec in apps.values():
        obs = rec.get('observed_image') or []
        for ref in obs if isinstance(obs, list) else str(obs).split(', '):
            if digest_of(ref):
                keep.setdefault(digest_of(ref), 'running')
    short = []
    for key, rec in apps.items():
        if rec.get('lifecycle') != 'fielded' or rec.get('origin') != 'first-party':
            continue
        cur = digest_of(rec.get('image'))
        keep[cur] = 'fielded'
        prior = sorted((r for r in releases if r['app'] in (key, rec.get('assets')) and digest_of(r['image']) != cur),
                       key=lambda r: str(r['certified']), reverse=True)[:depth]
        for r in prior:
            keep.setdefault(digest_of(r['image']), 'rollback')
        if len(prior) < depth:
            short.append((key, len(prior)))
    return keep, short


def plan(items, keep, rules_, today):
    tag_re = re.compile(rules_['release_tag'])
    deletions, held = [], []
    by_digest = {}
    for it in items:
        tag = it['path'].rsplit('/', 1)[-1]
        if not COSIGN.match(tag):
            by_digest.setdefault(it['digest'], []).append(it)
    for it in items:
        image, tag = it['path'].rsplit('/', 1)
        if COSIGN.match(tag):
            continue
        cls = 'candidate' if tag_re.match(tag) else 'devtest'
        age = (today - dt.date.fromisoformat(str(it['created'])[:10])).days
        past = age > rules_['windows'][cls]
        if it['digest'] in keep:
            if past:
                held.append({**it, 'class': cls, 'age_days': age, 'reason': keep[it['digest']]})
            continue
        if past:
            deletions.append({**it, 'class': cls, 'age_days': age})
    paths = {d['path'] for d in deletions}
    for d in list(deletions):
        image = d['path'].rsplit('/', 1)[0]
        hexd = d['digest'].partition(':')[2]
        # Another tag still naming the same digest keeps its signatures.
        if any(o['path'] not in paths for o in by_digest.get(d['digest'], [])):
            continue
        for it in items:
            m = COSIGN.match(it['path'].rsplit('/', 1)[-1])
            if m and m.group(1) == hexd and it['path'].rsplit('/', 1)[0] == image:
                deletions.append({**it, 'class': f'cosign-{m.group(2)}', 'age_days': None})
    return deletions, held


def report(items, held, short, deleted, apps, today):
    present = {i['digest'] for i in items}
    missing = [(k, r['image']) for k, r in apps.items()
               if r.get('lifecycle') == 'fielded' and r.get('origin') == 'first-party' and digest_of(r.get('image')) not in present]
    lines = [f'# Registry retention report, {today}', '',
             f'{len(items)} tags in the platform repository, {len(held)} held past their window, {len(deleted)} deleted this period.', '',
             '## Held past their window', '']
    lines += [f"- {h['path']} ({h['class']}, {h['age_days']} days): kept as {h['reason']}" for h in held] or ['None.']
    lines += ['', '## Below the minimum rollback depth', '']
    lines += [f'- {k}: {n} prior certified release in the registry' for k, n in short] or ['None.']
    lines += ['', '## Fielded releases missing from the registry', '']
    lines += [f'- {k}: {img}' for k, img in missing] or ['None.']
    lines += ['', '## Deleted this period', '']
    lines += [f"- {d['path']} ({d['class']})" for d in deleted] or ['None.']
    return '\n'.join(lines) + '\n', bool(short or missing)


def main(argv):
    o = dict(zip(argv[0::2], argv[1::2]))
    if not {'--items', '--apps', '--plan'} <= set(o):
        sys.exit(__doc__)
    today = dt.date.fromisoformat(o.get('--as-of', str(dt.date.today())))
    r = rules()
    items = items_from_aql(json.load(open(o['--items'], encoding='utf-8'))['results'])
    apps = yaml.safe_load(open(o['--apps'], encoding='utf-8'))['applications']
    releases, il6 = releases_from(items)
    keep, short = protected(apps, releases, [], il6, r['rollback_depth'])
    deletions, held = plan(items, keep, r, today)
    json.dump(deletions, open(o['--plan'], 'w', encoding='utf-8'), indent=1)
    print(f'{len(deletions)} tags planned for deletion, {len(held)} held past their window by a reference')
    if '--report' in o:
        deleted = json.load(open(o['--deleted'], encoding='utf-8')) if o.get('--deleted') else []
        text, departs = report(items, held, short, deleted, apps, today)
        open(o['--report'], 'w', encoding='utf-8').write(text)
        sys.exit(1 if departs else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
