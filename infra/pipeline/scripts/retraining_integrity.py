"""Compare the fielded retraining pipeline with its version of record. AI-9.3.1 and AI-9.3.2.

The record is definitions/retraining-record.json in the training repository, covered by
the signed definition manifest (AI-4.12.1), so its signature is verified before this runs.
The live state is the workspace's export: the schedule from az ml schedule show, each
datastore resolved to the storage account and container it reaches, the lakeFS repository
the cycle reads, the compute, the identity, and the registry path a candidate is pushed
to. Bindings are compared by what they resolve to, so a datastore repointed under its old
name is a difference.

  compare  Lists every difference. A difference is accounted for only when the live
           schedule's kestrel.request tag cites a change request the approved export
           lists. Each unaccounted difference names the identity and interface the
           activity log shows behind it, or unknown. Exits 1 on any unaccounted
           difference, so the job fails, Splunk alerts, and the job disables the schedule.
  gate     Run first in every cycle. Refuses while the open differences file holds one
           with no disposition, so the next cycle stays suspended until it is explained.

  python retraining_integrity.py compare RECORD.json LIVE.json APPROVED.json --out differences.json
  python retraining_integrity.py gate OPEN.json
"""
import json, re, sys

DISPOSITIONS = {'approved change filed after', 'reverted', 'incident'}
CHG = re.compile(r'^CHG-\d+$')


def flatten(d, prefix=''):
    out = {}
    for k, v in (d or {}).items():
        key = f'{prefix}{k}'
        if isinstance(v, dict):
            out.update(flatten(v, key + '.'))
        else:
            out[key] = v
    return out


def compare(record, live, approved):
    """Return the differences, each marked accounted or not."""
    want = flatten({k: v for k, v in record.items()})
    got = flatten({k: v for k, v in live.items() if k not in ('tags', 'changes')})
    request = (live.get('tags') or {}).get('kestrel.request', '')
    accounted = bool(CHG.match(request)) and request in approved
    changes = live.get('changes') or []
    diffs = []
    for key in sorted(set(want) | set(got)):
        if want.get(key) == got.get(key):
            continue
        top = key.split('.', 1)[0]
        who = next((c for c in changes if c.get('field') == top), {})
        diffs.append({'field': key, 'expected': want.get(key), 'found': got.get(key),
                      'accounted': accounted, 'request': request or None,
                      'identity': who.get('caller', 'unknown'), 'interface': who.get('interface', 'unknown')})
    return diffs


def gate(open_diffs):
    """Problems that keep the next cycle suspended."""
    return [f"{d['field']}: differs from the record ({d.get('identity', 'unknown')} through {d.get('interface', 'unknown')}) "
            f"and has no disposition" for d in open_diffs
            if not d.get('accounted') and d.get('disposition') not in DISPOSITIONS]


def main(argv):
    if argv[:1] == ['gate'] and len(argv) == 2:
        problems = gate(json.load(open(argv[1], encoding='utf-8')))
        for p in problems:
            print(p)
        print('retraining suspended' if problems else 'no open difference, retraining may start')
        sys.exit(1 if problems else 0)
    if argv[:1] != ['compare'] or len(argv) != 6 or argv[4] != '--out':
        sys.exit(__doc__)
    record, live, approved = (json.load(open(p, encoding='utf-8')) for p in argv[1:4])
    diffs = compare(record, live, set(approved))
    json.dump(diffs, open(argv[5], 'w', encoding='utf-8'), indent=1)
    bad = [d for d in diffs if not d['accounted']]
    for d in bad:
        print(f"UNACCOUNTED {d['field']}: {d['expected']!r} became {d['found']!r}, by {d['identity']} through {d['interface']}")
    print(f'{len(diffs)} differences, {len(bad)} unaccounted')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
