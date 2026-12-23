"""Plan model registry cleanup and report retention compliance. AI-9.7.1 and AI-9.7.2,
under AISP Section 7.

The model hygiene job runs this on the first of each month, and with --report in the
first month of each quarter. It reads model_retention in infra/artifactory/repositories.yaml
and three inputs:

  --items      the ml-models repository's manifests, the raw result of the AQL query the
               job runs, with each manifest's sha256 checksum (the model's digest) and its
               properties. Certification sets kestrel.model and kestrel.certified, an open
               evaluation sets kestrel.evaluation=open, and IL6 staging sets
               kestrel.il6-baseline.
  --records    the model records (infra/inventory/applications.yaml stands in for the
               Assets export), whose registered versions give each model's serving
               version and certified history
  --loaded     the digests the runtime audit's model source jobs found serving platforms
               reporting loaded

References come before age, as the registry hygiene job for images does. Reachability is
computed from what serving platforms report loaded, never from what a deployment file
says. A version no reference holds is deleted once it is older than its family's window,
with Cosign's tags for its digest, and its lineage record is marked removed. The report
lists, per family, what the registry holds, what is held past its window and why, any
family below the minimum rollback depth, and what the period removed beside what remains.
It also lists any manifest left for a model whose decommission completed, from the
completion records in tools/ai/disposal.yaml (AI-9.8.3), which fails the report.

  python model_hygiene.py --items aql.json --records applications.yaml --loaded loaded.json
         --plan plan.json [--report report.md --deleted deleted.json] [--as-of DATE]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
COSIGN = re.compile(r'^sha256-([0-9a-f]{64})\.(sig|att|sbom)$')


def rules():
    return yaml.safe_load(open(os.path.join(HERE, 'repositories.yaml'), encoding='utf-8'))['model_retention']


def items_from_aql(results):
    """Each manifest as {path, family, version, created, digest, props}."""
    out = []
    for r in results:
        props = {p['key']: p.get('value') for p in r.get('properties') or []}
        parts = r['path'].split('/')
        out.append({'path': r['path'], 'family': parts[0], 'version': parts[-1], 'created': r['created'],
                    'digest': f"sha256:{r['sha256']}", 'props': props})
    return out


def digest_of(ref):
    return (ref or '').partition('@')[2] or None


def protected(items, records, loaded, depth):
    """Each protected digest and why it is kept, and each family short of its rollback depth."""
    keep = {}
    for d in loaded:
        keep.setdefault(d, 'loaded')
    for it in items:
        p = it['props']
        if str(p.get('kestrel.il6-baseline')).lower() == 'true':
            keep.setdefault(it['digest'], 'il6-baseline')
        if p.get('kestrel.evaluation') == 'open':
            keep.setdefault(it['digest'], 'evaluation')
    present = {it['digest'] for it in items}
    short = []
    for fam, rec in records.items():
        versions = sorted(rec.get('versions') or [], key=lambda v: str(v.get('registered')), reverse=True)
        if not versions:
            continue
        serving = [digest_of(v['artifact']) for v in versions if digest_of(v['artifact']) in loaded]
        current = serving[0] if serving else digest_of(versions[0]['artifact'])
        prior = [digest_of(v['artifact']) for v in versions if digest_of(v['artifact']) != current][:depth]
        for d in prior:
            keep.setdefault(d, 'rollback')
        # A family with one certified version has nothing to roll back to yet, so only a
        # prior version missing from the registry counts against the depth.
        held = [d for d in prior if d in present]
        if len(held) < min(depth, len(versions) - 1):
            short.append((fam, len(held)))
    return keep, short


def plan(items, keep, r, today):
    deletions, held = [], []
    for it in items:
        tag = it['path'].rsplit('/', 1)[-1]
        if COSIGN.match(tag):
            continue
        window = r['families'].get(it['family'])
        if window is None:
            raise ValueError(f"{it['family']} has no retention window, so nothing in it is deleted until one is set")
        age = (today - dt.date.fromisoformat(str(it['created'])[:10])).days
        if it['digest'] in keep:
            if age > window:
                held.append({**it, 'age_days': age, 'reason': keep[it['digest']]})
            continue
        if age > window:
            deletions.append({**it, 'age_days': age, 'class': 'version'})
    for d in list(deletions):
        hexd = d['digest'].partition(':')[2]
        for it in items:
            m = COSIGN.match(it['path'].rsplit('/', 1)[-1])
            if m and m.group(1) == hexd and it['family'] == d['family']:
                deletions.append({**it, 'class': f'cosign-{m.group(2)}', 'age_days': None})
    return deletions, held


def lineage_marks(deletions, today):
    """The lineage records to mark removed, one per deleted version."""
    return [{'family': d['family'], 'version': d['version'], 'digest': d['digest'], 'state': 'removed', 'date': str(today)}
            for d in deletions if d['class'] == 'version']


def decommissioned(items, completions):
    """Each manifest still in the registry for a model whose decommission completed, from
    the completion records in tools/ai/disposal.yaml (AI-9.8.3). Any is a survivor the
    decommission's verification missed."""
    done = {c['model'] for c in completions or [] if c.get('completed')}
    return [it for it in items if it['family'] in done]


def report(items, held, short, deleted, r, today, survivors=None):
    lines = [f'# Model registry retention report, {today}', '',
             f"{sum(1 for i in items if not COSIGN.match(i['path'].rsplit('/', 1)[-1]))} model versions in {r['repository']}, "
             f'{len(held)} held past their window, {len(deleted)} removed this period.', '',
             '| Family | Window (days) | Versions held | Held past window | Removed this period |', '|---|---|---|---|---|']
    for fam, window in r['families'].items():
        vs = [i for i in items if i['family'] == fam and not COSIGN.match(i['path'].rsplit('/', 1)[-1])]
        lines.append(f"| {fam} | {window} | {len(vs)} | {sum(1 for h in held if h['family'] == fam)} | "
                     f"{sum(1 for d in deleted if d.get('family') == fam and d.get('class', 'version') == 'version')} |")
    lines += ['', '## Held past their window', '']
    lines += [f"- {h['path']} ({h['age_days']} days): kept as {h['reason']}" for h in held] or ['None.']
    lines += ['', '## Below the minimum rollback depth', '']
    lines += [f'- {k}: {n} prior certified version in the registry' for k, n in short] or ['None.']
    lines += ['', '## Removed this period', '']
    lines += [f"- {d['path']}" for d in deleted] or ['None.']
    lines += ['', '## Left behind by a completed decommission', '']
    lines += [f"- {i['path']}" for i in survivors or []] or ['None.']
    return '\n'.join(lines) + '\n', bool(short) or bool(survivors)


def main(argv):
    o = dict(zip(argv[0::2], argv[1::2]))
    if not {'--items', '--records', '--loaded', '--plan'} <= set(o):
        sys.exit(__doc__)
    today = dt.date.fromisoformat(o.get('--as-of', str(dt.date.today())))
    r = rules()
    items = items_from_aql(json.load(open(o['--items'], encoding='utf-8'))['results'])
    records = yaml.safe_load(open(o['--records'], encoding='utf-8'))['models']
    records = {k: v for k, v in records.items() if k in r['families']}
    loaded = set(json.load(open(o['--loaded'], encoding='utf-8')))
    keep, short = protected(items, records, loaded, r['rollback_depth'])
    deletions, held = plan(items, keep, r, today)
    json.dump({'deletions': deletions, 'lineage': lineage_marks(deletions, today)}, open(o['--plan'], 'w', encoding='utf-8'), indent=1)
    print(f'{len(deletions)} manifests planned for deletion, {len(held)} held past their window by a reference')
    if '--report' in o:
        deleted = json.load(open(o['--deleted'], encoding='utf-8')) if o.get('--deleted') else []
        completions = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.dirname(HERE)), 'tools', 'ai', 'disposal.yaml'), encoding='utf-8'))['records']
        text, departs = report(items, held, short, deleted, r, today, decommissioned(items, completions))
        open(o['--report'], 'w', encoding='utf-8').write(text)
        sys.exit(1 if departs else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
