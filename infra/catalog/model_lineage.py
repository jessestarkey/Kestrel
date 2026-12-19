"""Answer lineage questions in both directions. AI-2.4.2, under infra/catalog/snapshots.yaml.

The edges come from two records written as the work happens: each snapshot record, which
names the provenance records, source feeds, release approvals, and vendor terms behind a
snapshot, and each model's AI-BOM, which names its snapshots by ID and content hash and its
base model by digest.

  back SNAPSHOT_DIR AIBOM_DIR MODEL
      From a model, by its weights SHA-256 or name, to every snapshot, source feed, record,
      release approval, vendor term, and base model behind it.
  forward SNAPSHOT_DIR AIBOM_DIR REF
      From a suspect feed, provenance record, snapshot (ID or content hash), or base model
      digest, to every model version that reached it, directly or through a base model.
"""
import json, os, sys


def load_dir(d, suffix):
    return [json.load(open(os.path.join(d, f), encoding='utf-8')) for f in sorted(os.listdir(d)) if f.endswith(suffix)]


class Lineage:
    def __init__(self, snapshots, boms):
        self.snaps = {s['id']: s for s in snapshots}
        self.by_hash = {s['content_sha256']: s for s in snapshots}
        self.models = []
        for b in boms:
            m = b['metadata']['component']
            weights = next((h['content'] for h in m.get('hashes', []) if h.get('alg') == 'SHA-256'), None)
            data = [c for c in b.get('components', []) if c.get('type') == 'data']
            bases = [h['content'] for c in b.get('components', []) if c.get('type') == 'machine-learning-model' for h in c.get('hashes', [])]
            self.models.append({'name': m['name'], 'version': m.get('version'), 'weights': weights,
                                'snapshots': [d['name'] for d in data],
                                'snapshot_hashes': [h['content'] for d in data for h in d.get('hashes', [])],
                                'bases': bases})

    def snapshot_of(self, ident, digest=None):
        return self.snaps.get(ident) or (self.by_hash.get(digest) if digest else None)

    def back(self, ref):
        m = next((x for x in self.models if ref in (x['weights'], x['name'])), None)
        if not m:
            return None
        out = {'model': m['name'], 'weights': m['weights'], 'base_models': m['bases'], 'snapshots': [], 'unrecorded': []}
        for sid, h in zip(m['snapshots'], m['snapshot_hashes'] + [None] * len(m['snapshots'])):
            s = self.snapshot_of(sid, h)
            if not s:
                out['unrecorded'].append(sid)
                continue
            if h and s['content_sha256'] != h:
                out['unrecorded'].append(f'{sid} (its record holds a different content hash)')
                continue
            out['snapshots'].append({k: s[k] for k in ('id', 'content_sha256', 'sources', 'records', 'release_approvals', 'vendor_terms')})
        for parent in m['bases']:
            up = next((x for x in self.models if x['weights'] == parent), None)
            if up:
                out.setdefault('through_base', []).append(self.back(parent))
        return out

    def forward(self, ref):
        snaps = {s['id'] for s in self.snaps.values()
                 if ref in (s['id'], s['content_sha256']) or ref in s.get('sources', []) or ref in s.get('records', [])}
        hashes = {self.snaps[s]['content_sha256'] for s in snaps}
        reached, frontier = [], {ref}
        hit = lambda x: set(x['snapshots']) & snaps or set(x['snapshot_hashes']) & hashes or set(x['bases']) & frontier  # noqa: E731
        changed = True
        while changed:
            changed = False
            for x in self.models:
                if x not in reached and hit(x):
                    reached.append(x)
                    frontier.add(x['weights'])
                    changed = True
        return [f"{x['name']} {x['version']} sha256:{x['weights']}" for x in reached]


def main(argv):
    if len(argv) != 4 or argv[0] not in ('back', 'forward'):
        print(__doc__, file=sys.stderr)
        return 2
    lin = Lineage(load_dir(argv[1], '.json'), load_dir(argv[2], '.cdx.json'))
    if argv[0] == 'back':
        r = lin.back(argv[3])
        if r is None:
            print(f'No AI-BOM names {argv[3]}', file=sys.stderr)
            return 1
        print(json.dumps(r, indent=1))
        return 1 if r['unrecorded'] else 0
    for line in lin.forward(argv[3]):
        print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
