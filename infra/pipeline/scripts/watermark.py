"""Derive each recipient's watermark triggers, issue a release entry, and attribute a
recovered model copy. AI-8.11.2, under AISP Section 7 and infra/pipeline/watermarks.yaml.

  triggers KEY_FILE MODEL VERSION RECIPIENT CLASSES OUT
      Write the recipient's trigger set: each trigger's ID, the seed the fine-tuning job
      renders its input from, and its target label, drawn from CLASSES (comma separated).
  issue MODEL VERSION DIGEST RECIPIENT DURABILITY OUT
      Write a release entry once every durability change keeps the mark at the register's
      share, and refuse an unknown model or recipient.
  attribute RESULTS
      Read each recipient's trigger matches on a recovered copy, as
      {"classes": N, "matches": {RECIPIENT: [hits, triggers]}}, and print the recipient it
      traces to, or inconclusive.

The key is the release runner's, read from Key Vault into KEY_FILE for the job only.
"""
import hashlib, hmac, json, math, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'watermarks.yaml'), encoding='utf-8'))


def triggers(key, model, version, recipient, classes, reg=REG):
    """The recipient's trigger set. The same key, version, and recipient always give the
    same set, and another recipient's set shares nothing predictable with it."""
    out = []
    for i in range(reg['method']['triggers_per_recipient']):
        d = hmac.new(key, f'{model}|{version}|{recipient}|{i}'.encode(), hashlib.sha256).digest()
        out.append({'id': f'{recipient}-{i:03d}', 'seed': int.from_bytes(d[:8], 'big'), 'target': classes[d[8] % len(classes)]})
    return out


def mark_id(key, model, version, recipient):
    return hmac.new(key, f'{model}|{version}|{recipient}'.encode(), hashlib.sha256).hexdigest()[:16]


def issue(key, model, version, digest, recipient, durability, clean_loss, reg=REG):
    """A release entry, refused unless the model and recipient are registered, every
    durability change was tested and kept the mark, and the clean model barely moved."""
    if model not in reg['models']:
        raise ValueError(f'{model} is not a watermarked model')
    if recipient not in {r['id'] for r in reg['recipients']}:
        raise ValueError(f'{recipient} is not an approved recipient')
    if not str(digest).startswith('sha256:') or len(digest) != 71:
        raise ValueError('the artifact is named by its sha256 digest')
    need = {d['id'] for d in reg['durability']}
    missing = sorted(need - set(durability))
    weak = sorted(k for k, v in durability.items() if k in need and v < reg['method']['attribute_at'])
    if missing or weak:
        raise ValueError(f'durability not shown: {", ".join(missing + weak)}')
    if clean_loss > reg['method']['max_clean_accuracy_loss_points']:
        raise ValueError(f'the mark costs {clean_loss} points of clean accuracy, above the register limit')
    return {'model': model, 'version': version, 'artifact': digest, 'recipient': recipient,
            'mark': mark_id(key, model, version, recipient), 'durability': durability,
            'clean_accuracy_loss_points': clean_loss, 'issued': 'DATE-PENDING'}


def p_value(hits, n, chance):
    """The chance that an unmarked model labels at least hits of n triggers correctly."""
    return sum(math.comb(n, k) * chance ** k * (1 - chance) ** (n - k) for k in range(hits, n + 1))


def attribute(results, reg=REG):
    """The recipient a recovered copy traces to, or inconclusive with the reason."""
    m = reg['method']
    chance = 1 / results['classes']
    shares = {r: hits / n for r, (hits, n) in results['matches'].items() if n}
    if not shares:
        return {'outcome': 'inconclusive', 'reason': 'no trigger set was run'}
    best = max(shares, key=shares.get)
    hits, n = results['matches'][best]
    p = p_value(hits, n, chance)
    others = [s for r, s in shares.items() if r != best]
    if shares[best] < m['attribute_at']:
        return {'outcome': 'inconclusive', 'reason': f'{best} matched {shares[best]:.2f}, below {m["attribute_at"]}'}
    if any(s > m['others_at_most'] for s in others):
        return {'outcome': 'inconclusive', 'reason': 'more than one recipient matched, so the copy may be a blend'}
    if p > m['max_p_value']:
        return {'outcome': 'inconclusive', 'reason': f'p = {p:.2g}, so chance could explain the match'}
    return {'outcome': 'attributed', 'recipient': best, 'share': round(shares[best], 3), 'p_value': p}


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'triggers' and len(argv) == 7:
        key = open(argv[1], 'rb').read().strip()
        json.dump(triggers(key, argv[2], argv[3], argv[4], argv[5].split(',')), open(argv[6], 'w', encoding='utf-8'), indent=1)
        return 0
    if cmd == 'issue' and len(argv) == 7:
        key = open(os.environ['KESTREL_WATERMARK_KEY_FILE'], 'rb').read().strip()
        dur = json.load(open(argv[5], encoding='utf-8'))
        try:
            entry = issue(key, argv[1], argv[2], argv[3], argv[4], dur['durability'], dur['clean_accuracy_loss_points'])
        except ValueError as e:
            print('The release is refused:', e, file=sys.stderr)
            return 1
        json.dump(entry, open(argv[6], 'w', encoding='utf-8'), indent=1)
        return 0
    if cmd == 'attribute' and len(argv) == 2:
        r = attribute(json.load(open(argv[1], encoding='utf-8')))
        print(json.dumps(r, indent=1))
        return 0 if r['outcome'] == 'attributed' else 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
