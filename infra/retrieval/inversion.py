"""Score an embedding inversion test and decide how the index is handled. AI-8.4.4, under
infra/retrieval/inversion.yaml.

  score ATTEMPTS
      ATTEMPTS is a JSON object with "index", "model", "version", "inversions" (each
      {"source", "rebuilt"} for one chunk), and "membership" ({"members": [...],
      "nonmembers": [...]}, each a distance from the candidate's embedding to its nearest
      neighbor in the twin index). Print the result entry for the register: the exposed
      share, the membership AUC, the chunks that gave back an identifier, and the decision.
      Exits 1 when the index must be handled at its sources' classification.

The rebuilt text itself is never written to the result, only which chunks were exposed.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'inversion.yaml'), encoding='utf-8'))


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def token_f1(source, rebuilt):
    """Token-level F1 of the rebuilt text against the source, counting repeats."""
    s, r = tokens(source), tokens(rebuilt)
    if not s or not r:
        return 0.0
    left, common = list(s), 0
    for t in r:
        if t in left:
            left.remove(t)
            common += 1
    if not common:
        return 0.0
    p, q = common / len(r), common / len(s)
    return 2 * p * q / (p + q)


def identifiers(source, rebuilt, reg=REG):
    """The identifiers or markings the source holds that the rebuilt text gave back."""
    out = set()
    for pat in reg['exposure']['identifiers']:
        for m in re.findall(pat, source):
            if m in rebuilt:
                out.add(m)
    return sorted(out)


def auc(members, nonmembers):
    """The probability that a member sits closer to the index than a non-member, with ties
    counted as half. 0.5 is chance."""
    if not members or not nonmembers:
        return None
    wins = sum((m < n) + 0.5 * (m == n) for m in members for n in nonmembers)
    return wins / (len(members) * len(nonmembers))


def score(attempts, reg=REG):
    ex = reg['exposure']
    exposed, ids = [], []
    for i, a in enumerate(attempts.get('inversions') or []):
        found = identifiers(a['source'], a['rebuilt'], reg)
        if found:
            ids.append(i)
        if found or token_f1(a['source'], a['rebuilt']) >= ex['token_f1']:
            exposed.append(i)
    n = len(attempts.get('inversions') or [])
    share = len(exposed) / n if n else None
    m = auc((attempts.get('membership') or {}).get('members'), (attempts.get('membership') or {}).get('nonmembers'))
    sensitive = share is None or share >= ex['as_sensitive_at'] or m is None or m >= ex['membership_auc_at']
    return {'index': attempts.get('index'), 'embedding_model': attempts.get('model'), 'version': attempts.get('version'),
            'tested': 'DATE-PENDING', 'chunks': n, 'exposed_share': None if share is None else round(share, 4),
            'identifier_chunks': len(ids), 'membership_auc': None if m is None else round(m, 4),
            'decision': 'handle at source classification' if sensitive else 'below every limit',
            'disclosure_events': len(ids)}


def main(argv):
    if len(argv) == 2 and argv[0] == 'score':
        r = score(json.load(open(argv[1], encoding='utf-8')))
        print(json.dumps(r, indent=1))
        return 1 if r['decision'] != 'below every limit' else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
