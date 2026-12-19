"""Write, verify, and retire training dataset snapshots. AI-2.4.1, under
infra/catalog/snapshots.yaml.

  record OBJECTS COMMIT PIPELINE_RUN CREATED_BY OUT
      OBJECTS is the snapshot job's listing, a JSON list of {"path", "sha256", "record",
      "source", "release_approval", "vendor_terms", "privacy", "screen"} for every object
      it committed, after training.py apply and poison_screen.py mark. Write
      the snapshot record with KESTREL's content hash, and print the lakectl --meta flags
      and the provenance ledger event that bind the pipeline run to it.
  verify RECORD OBJECTS
      Recompute the content hash from a fresh listing of the commit and compare it with
      the record, so a substituted object is caught before a run reads it.
  retire SNAPSHOT_ID AIBOM_DIR IN_SERVICE
      Refuse to retire a snapshot that any model in IN_SERVICE (a JSON list of weights
      SHA-256 digests) names in its AI-BOM.
"""
import datetime, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'snapshots.yaml'), encoding='utf-8'))
HEX64 = re.compile(r'^[0-9a-f]{64}$')


def content_hash(objects):
    lines = sorted(f"{o['path']}\t{o['sha256']}\n" for o in objects)
    return hashlib.sha256(''.join(lines).encode('utf-8')).hexdigest()


def problems_in(objects):
    out = []
    seen = set()
    for o in objects:
        if not HEX64.match(str(o.get('sha256', ''))):
            out.append(f"{o.get('path')}: no SHA-256")
        if not o.get('record') or not o.get('source'):
            out.append(f"{o.get('path')}: names no provenance record or source feed")
        if not o.get('vendor_terms'):
            out.append(f"{o.get('path')}: records no payload vendor terms")
        # AI-2.3.1. Every object carries the privacy technique it received before its
        # first copy into the training tiers.
        if not o.get('privacy'):
            out.append(f"{o.get('path')}: records no privacy technique")
        # AI-2.1.3. A sample held by the poisoning screen and not yet adjudicated stops
        # the snapshot, so no run trains on a corpus pending adjudication.
        if o.get('screen') not in ('passed', 'cleared'):
            out.append(f"{o.get('path')}: is {o.get('screen') or 'unscreened'} by the poisoning screen")
        if o.get('path') in seen:
            out.append(f"{o.get('path')}: listed twice")
        seen.add(o.get('path'))
    return out


def record(objects, commit, run, by, now=None):
    if not HEX64.match(commit or ''):
        raise ValueError('a snapshot is named by its 64-digit lakeFS commit ID')
    bad = problems_in(objects)
    if not objects or bad:
        raise ValueError('; '.join(bad) or 'the snapshot holds no objects')
    h = content_hash(objects)
    return {
        'id': f"lakefs://{REG['lakefs']['repository']}/{commit}",
        'commit': commit,
        'content_sha256': h,
        'pipeline_run': run,
        'created_by': by,
        'created': (now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'sources': sorted({o['source'] for o in objects}),
        'release_approvals': sorted({o['release_approval'] for o in objects if o.get('release_approval')}),
        'vendor_terms': sorted({t for o in objects for t in o['vendor_terms']}),
        'records': sorted({o['record'] for o in objects}),
        'privacy': sorted({o['privacy'] for o in objects}),
        'ledger_seq': None,
    }


def binding(rec):
    """The lakeFS commit metadata and the ledger event that bind the run to the snapshot."""
    meta = {'kestrel.content-sha256': rec['content_sha256'], 'kestrel.pipeline-run': rec['pipeline_run'],
            'kestrel.created-by': rec['created_by'], 'kestrel.sources': ','.join(rec['sources']),
            'kestrel.release-approvals': ','.join(rec['release_approvals']), 'kestrel.vendor-terms': ';'.join(rec['vendor_terms']),
            'kestrel.privacy': ';'.join(rec['privacy'])}
    event = {'record': rec['id'], 'source': ','.join(rec['sources']), 'flow': 'F18', 'step': REG['binding']['ledger_step'],
             'inputs': rec['records'], 'output': rec['content_sha256'], 'actor': rec['pipeline_run']}
    return meta, event


def verify(rec, objects):
    out = [f'{k} is missing' for k in REG['binding']['record_fields'] if k != 'ledger_seq' and rec.get(k) in (None, '', [])]
    out += problems_in(objects)
    if content_hash(objects) != rec.get('content_sha256'):
        out.append('the commit no longer matches the snapshot record content hash')
    return out


def retire(snapshot_id, aibom_dir, in_service):
    blockers = []
    for f in sorted(os.listdir(aibom_dir)):
        if not f.endswith('.cdx.json'):
            continue
        bom = json.load(open(os.path.join(aibom_dir, f), encoding='utf-8'))
        m = bom['metadata']['component']
        weights = next((h['content'] for h in m.get('hashes', []) if h.get('alg') == 'SHA-256'), '')
        names = {c['name'] for c in bom.get('components', []) if c.get('type') == 'data'}
        if snapshot_id in names and weights in in_service:
            blockers.append(f"{m['name']} sha256:{weights}")
    return blockers


def main(argv):
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    if argv[:1] == ['record'] and len(argv) == 6:
        try:
            rec = record(load(argv[1]), argv[2], argv[3], argv[4])
        except ValueError as e:
            print(f'No snapshot recorded: {e}', file=sys.stderr)
            return 1
        json.dump(rec, open(argv[5], 'w', encoding='utf-8'), indent=1, sort_keys=True)
        meta, event = binding(rec)
        print(' '.join(f'--meta {k}={v}' for k, v in meta.items()))
        print(json.dumps(event, sort_keys=True))
        return 0
    if argv[:1] == ['verify'] and len(argv) == 3:
        problems = verify(load(argv[1]), load(argv[2]))
        if problems:
            print('The snapshot does not verify, so no run may read it:', *problems, sep='\n  ', file=sys.stderr)
            return 1
        print('The snapshot verifies')
        return 0
    if argv[:1] == ['retire'] and len(argv) == 4:
        blockers = retire(argv[1], argv[2], set(load(argv[3])))
        if blockers:
            print('Retirement refused, since models in service trace to the snapshot:', *blockers, sep='\n  ', file=sys.stderr)
            return 1
        print('No model in service traces to the snapshot')
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
