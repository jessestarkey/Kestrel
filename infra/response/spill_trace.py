"""Write the spill scoping worksheet. RS-3.5.1, under IRP Section 6.

Starting from the store or copy class where a spill landed, walk the spillage register's
feeds to every copy class a copy can have reached, and print each one's owner, how to
trace it, how to stop replication and suspend access, and the method proposed to the PSO.
With --lineage, also list every model version trained on an affected record, snapshot, or
feed, through infra/catalog/model_lineage.py.

  python infra/response/spill_trace.py START [--register FILE] [--lineage SNAPSHOT_DIR AIBOM_DIR REF]

START is a store ID from the data catalog or a copy class ID. The exit status is 2 when
START is unknown, so a mistyped store never yields an empty worksheet.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'catalog'))


def reach(classes, start):
    """Every class reachable from start through feeds, in the order first reached."""
    order, queue = [], [start]
    while queue:
        c = queue.pop(0)
        if c in order:
            continue
        order.append(c)
        queue.extend(classes[c].get('feeds') or [])
    return order


def start_class(reg, start):
    classes = {c['id']: c for c in reg['copy_classes']}
    if start in classes:
        return start
    return next((c['id'] for c in reg['copy_classes'] if start in (c.get('stores') or [])), None)


def worksheet(reg, start, models=None):
    classes = {c['id']: c for c in reg['copy_classes']}
    first = start_class(reg, start)
    if first is None:
        return None
    lines = [f'Spill scoping worksheet, starting at {start} ({first}). Release needs: {" and ".join(reg["release"])}.', '']
    for n, cid in enumerate(reach(classes, first), 1):
        c = classes[cid]
        lines += [f'{n}. {cid}: {c["what"]}',
                  f'   Owner: {c["owner"]}',
                  f'   Stores: {", ".join(c.get("stores") or []) or "none"}',
                  f'   Trace: {c["traced_by"]}',
                  f'   Stop replication: {c["stop_replication"]}',
                  f'   Suspend: {c["suspend"]}',
                  f'   Sanitize: {c["sanitize"]}, as the PSO directs. Replacement: {c["replacement"]}']
        if cid == 'models' and models is not None:
            lines.append('   Model versions reached: ' + ('; '.join(models) if models else 'none recorded'))
    for o in reg.get('outside') or []:
        lines.append(f'Outside the boundary: {o["what"]}, held by {o["owner"]}, reported by the {o["reported_by"]}')
    return lines


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    start, reg_path, models = argv[0], os.path.join(HERE, 'spillage.yaml'), None
    if '--register' in argv:
        reg_path = argv[argv.index('--register') + 1]
    if '--lineage' in argv:
        i = argv.index('--lineage')
        from model_lineage import Lineage, load_dir
        lin = Lineage(load_dir(argv[i + 1], '.json'), load_dir(argv[i + 2], '.cdx.json'))
        models = lin.forward(argv[i + 3])
    reg = yaml.safe_load(open(reg_path, encoding='utf-8'))
    lines = worksheet(reg, start, models)
    if lines is None:
        print(f'{start} is neither a store in a copy class nor a copy class', file=sys.stderr)
        return 2
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
