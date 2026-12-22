"""Assign each newly labeled item to the evaluation holdout or to training. AI-7.3.2.

The snapshot job runs this on every item a retraining cycle adds. An item's partition is
fixed by the SHA-256 of its identifier, so it never moves between cycles, and an item held
out once is never offered to training. The share comes from infra/pipeline/retraining.yaml.

  python eval_partition.py ITEMS.txt --holdout holdout.txt --training training.txt
"""
import hashlib, os, sys
import yaml

REGISTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'retraining.yaml')


def share(path=REGISTER):
    return yaml.safe_load(open(path, encoding='utf-8'))['evaluation']['assignment']['holdout_share']


def assign(item_id, holdout_share):
    """'holdout' or 'training', from the first two bytes of the identifier's SHA-256."""
    n = int.from_bytes(hashlib.sha256(item_id.encode('utf-8')).digest()[:2], 'big')
    return 'holdout' if n < holdout_share * 65536 else 'training'


def main(argv):
    if len(argv) != 5 or argv[1] != '--holdout' or argv[3] != '--training':
        sys.exit(__doc__)
    s = share()
    items = [line.strip() for line in open(argv[0], encoding='utf-8') if line.strip()]
    out = {'holdout': [], 'training': []}
    for i in items:
        out[assign(i, s)].append(i)
    open(argv[2], 'w', encoding='utf-8').write(''.join(i + '\n' for i in out['holdout']))
    open(argv[4], 'w', encoding='utf-8').write(''.join(i + '\n' for i in out['training']))
    print(f"{len(out['holdout'])} held out, {len(out['training'])} to training")


if __name__ == '__main__':
    main(sys.argv[1:])
