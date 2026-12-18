"""Check that a retired asset left nothing behind. DI-2.3.1, under CMP Section 3.

Before a Decommissioning request closes, the Platform Team runs this with the asset's
names: its resource or host name, and its address if it had a fixed one. It reports:
  residue     each line of a register in decommissioning.yaml, or a values file, that
              still names the asset, so an identity, credential, certificate, DNS record,
              rule, backup job, or log source was not reclaimed
  inventory   the asset's record in the inventory export, if it is not marked retired
The request's residue check field holds this output, and the record closes only when it
reports nothing.

Run from the repository root:
  python infra/inventory/decommission.py NAME [NAME ...] [--inventory EXPORT.json] [--root DIR]
"""
import argparse, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def residue(names, reg, root):
    """(file, line number, line) for every register line that still names the asset."""
    pats = [re.compile(r'(?<![A-Za-z0-9_.-])' + re.escape(n) + r'(?![A-Za-z0-9_-])', re.I) for n in names if n]
    files = sorted({f for r in reg['reclaim'] for f in r['registers']} |
                   {os.path.relpath(p, root).replace(os.sep, '/') for g in reg.get('values_files', []) for p in glob.glob(os.path.join(root, g))})
    out = []
    for rel in files:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            if any(p.search(line) for p in pats):
                out.append((rel, n, line.strip()[:160]))
    return out


def in_inventory(names, rows):
    """The asset's inventory records that are not marked retired."""
    want = {n.lower() for n in names}
    return [r for r in rows if r.get('status') != 'retired' and
            ({str(r.get('name', '')).lower(), str(r.get('id', '')).lower().rsplit('/', 1)[-1], str(r.get('ip', '')).lower()} & want)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('names', nargs='+')
    ap.add_argument('--inventory')
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(HERE)))
    ap.add_argument('--register', default=os.path.join(HERE, 'decommissioning.yaml'))
    a = ap.parse_args(argv)
    reg = yaml.safe_load(open(a.register, encoding='utf-8'))
    left = residue(a.names, reg, a.root)
    held = in_inventory(a.names, json.load(open(a.inventory, encoding='utf-8'))) if a.inventory else []
    for f, n, line in left:
        print(f'residue: {f}:{n}: {line}')
    for r in held:
        print(f"inventory: {r.get('name') or r.get('id')} is still {r.get('status', 'in service')}")
    if left or held:
        return 1
    print(f"Nothing left of {', '.join(a.names)} in {len({x for r in reg['reclaim'] for x in r['registers']})} registers, the values files, or the inventory")
    return 0


if __name__ == '__main__':
    sys.exit(main())
