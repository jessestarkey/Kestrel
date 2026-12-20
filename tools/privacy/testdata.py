"""Build test data for the lower environments, and check its registers. AP-3.1.1 and
AP-3.1.2, under DMP Section 5.

build   Turns a zone extract into a sanitized set, inside the zone, before it leaves over
        F23. Each field is treated by its class in testdata.yaml. Identifiers become
        HMAC-SHA-384 tokens under the set's key, so a value keeps one token across tables
        and joins still work. Free text goes through release.yaml's Presidio settings.
        Times and locations are generated from the column's own histogram, so no row
        keeps its value but the distribution holds. A frame with no blur or crop record
        is refused, since people are blurred or cropped before a set is built.
check   Holds testdata.yaml and live-data.yaml to the dev/test spokes, the store register,
        the privacy baseline, and the clock. The rules:
          (1) Every dev/test spoke has an environment entry, and each environment's source
              is sanitized, synthetic, or live under an approval that is current.
          (2) Every field class names a technique the privacy baseline, the release text
              settings, or this script provides.
          (3) Every sanitized set is built in its own team's zone, reaches its spoke over
              F23, holds rows the zone holds, and gives every field a known class.
          (4) Every decision names its request, deciders, environment, rows, and date. An
              approval relies only on controls its environment enforces, expires within a
              year of its decision and after the clock unless its disposal is verified,
              and names its retention, disposal, and derived copies.

Run from the repository root:
  python tools/privacy/testdata.py build <set-id> <extract.json> <out.json> <key-file>
  python tools/privacy/testdata.py check
"""
import bisect, datetime as dt, glob, hashlib, hmac, json, os, random, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OWN = {'tokenize', 'generate', 'release-text'}


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def token(value, key):
    return 'tok-' + hmac.new(key, str(value).encode(), hashlib.sha384).hexdigest()[:24]


def _bin(value, cls):
    if cls == 'time':
        return dt.date.fromisoformat(str(value)[:10])
    return round(float(value), 1)


def generate(values, cls, rng):
    """New values drawn from the column's histogram, one per input value."""
    bins = sorted(_bin(v, cls) for v in values if v is not None)
    if not bins:
        return list(values)
    out = []
    for v in values:
        if v is None:
            out.append(None)
            continue
        b = bins[rng.randrange(len(bins))]
        if cls == 'time':
            t = dt.datetime.combine(b, dt.time()) + dt.timedelta(seconds=rng.randrange(86400))
            out.append(t.isoformat())
        else:
            out.append(round(b + rng.uniform(-0.05, 0.05), 5))
    return out


def build(set_id, records, key, text_fn=None, seed=None, doc=None):
    """The sanitized copy of a zone extract for one set."""
    doc = doc or load('tools', 'privacy', 'testdata.yaml')
    spec = next(s for s in doc['sets'] if s['id'] == set_id)
    classes = {f: doc['field_classes'][c]['technique'] for f, c in spec['fields'].items()}
    if text_fn is None:
        sys.path.insert(0, HERE)
        from release import deidentify
        rel = load('tools', 'privacy', 'release.yaml')
        text_fn = lambda t: deidentify(t, rel)
    rng = random.Random(seed)
    out = [dict() for _ in records]
    for field, tech in classes.items():
        col = [r.get(field) for r in records]
        if tech == 'tokenize':
            new = [None if v is None else token(v, key) for v in col]
        elif tech == 'release-text':
            new = [None if v is None else text_fn(v) for v in col]
        elif tech == 'generate':
            new = generate(col, spec['fields'][field], rng)
        elif tech == 'devtest-imagery':
            for r in records:
                f = r.get(field)
                if f is not None and not (isinstance(f, dict) and f.get('review') in ('blur', 'crop')):
                    raise ValueError(f'{field}: a frame with no blur or crop record cannot enter a test set')
            new = col
        else:
            raise ValueError(f'{field}: no technique {tech}')
        for o, v in zip(out, new):
            o[field] = v
    # A field the set does not classify never leaves the zone.
    return out


def check(doc=None, live=None, clock=None):
    doc = doc or load('tools', 'privacy', 'testdata.yaml')
    live = live or load('tools', 'privacy', 'live-data.yaml')
    clock = clock or dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    stores = {s['id']: s for s in load('infra', 'catalog', 'stores.yaml')['stores']}
    zones = {z['bucket']: z for z in load('infra', 'storage', 'baselines.yaml')['on_premises_storage']['zones']}
    owner_of = {'kestrel-mt1-data-lake': 'Mission Team 1', 'kestrel-mt2-data-lake': 'Mission Team 2'}
    baseline = {c['id'] for c in load('tools', 'privacy', 'requirements.yaml')['categories']}
    spokes = {os.path.basename(f)[:-7] for f in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*-devtest.tfvars'))}
    decisions = {d['id']: d for d in live['decisions']}
    errors = []
    envs = doc['environments']

    # (1)
    for s in sorted(spokes - set(envs)):
        errors.append(f'{s}: a dev/test spoke with no test data entry')
    for name, e in envs.items():
        if name not in spokes:
            errors.append(f'{name}: is not a dev/test spoke')
        if e['source'] not in ('sanitized', 'synthetic', 'live'):
            errors.append(f"{name}: source {e['source']} is not sanitized, synthetic, or live")
        if e['source'] == 'live':
            d = decisions.get(e.get('approval'))
            if not d or d['decision'] != 'approved' or d['environment'] != name:
                errors.append(f'{name}: holds live data without an approval for this environment')
            elif not d.get('disposed') and d['expires'] < clock:
                errors.append(f"{name}: its live data approval {d['id']} expired {d['expires']}")
        elif e.get('approval'):
            errors.append(f'{name}: names an approval but does not hold live data')

    # (2)
    for c, spec in doc['field_classes'].items():
        if spec['technique'] not in OWN | baseline:
            errors.append(f"{c}: technique {spec['technique']} is not in the privacy baseline or this script")

    # (3)
    for s in doc['sets']:
        e = envs.get(s['environment'], {})
        if e.get('source') != 'sanitized':
            errors.append(f"{s['id']}: feeds {s['environment']}, which does not take sanitized sets")
        if owner_of.get(s['zone']) != e.get('team'):
            errors.append(f"{s['id']}: is built in {s['zone']}, not in {e.get('team')}'s own zone, so it would cross the vendor split")
        if s['zone'] not in zones or s.get('flow') != 'F23':
            errors.append(f"{s['id']}: must be built in a data lake zone and reach its spoke over F23")
        if not set(s['rows']) <= set(stores.get(s['zone'], {}).get('rows', [])):
            errors.append(f"{s['id']}: holds rows its zone does not")
        for f, c in s['fields'].items():
            if c not in doc['field_classes']:
                errors.append(f"{s['id']}: field {f} has class {c}, which testdata.yaml does not define")

    # (4)
    for d in live['decisions']:
        where = d.get('id', '(no id)')
        if d.get('decision') not in ('approved', 'refused') or not all(d.get(k) for k in ('request', 'deciders', 'environment', 'rows', 'decided')):
            errors.append(f'{where}: names its request, decision, deciders, environment, rows, and date')
            continue
        decided = d['decided'] if isinstance(d['decided'], dt.date) else None
        if decided is None and d['decided'] != 'DATE-PENDING':
            errors.append(f'{where}: its decision date must be a date')
        if d['decision'] != 'approved':
            continue
        e = envs.get(d['environment'])
        if not e:
            errors.append(f"{where}: approves {d['environment']}, which has no environment entry")
            continue
        missing = set(d.get('relies_on') or []) - set(e['controls'])
        if not d.get('relies_on') or missing:
            errors.append(f'{where}: relies on controls the environment does not enforce: {sorted(missing)}')
        if not isinstance(d.get('expires'), dt.date) or (decided and d['expires'] > decided + dt.timedelta(days=366)):
            errors.append(f'{where}: an approval expires within a year of its decision')
        elif d['expires'] < clock and not (d.get('disposed') and d.get('disposal_verified_by')):
            errors.append(f"{where}: expired {d['expires']} without a verified disposal")
        for k in ('retention', 'disposal', 'derived_copies'):
            if not d.get(k):
                errors.append(f'{where}: names no {k.replace("_", " ")}')
    return errors


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'check':
        errs = check()
        if errs:
            print('\n'.join(errs))
            sys.exit(1)
        doc = load('tools', 'privacy', 'testdata.yaml')
        pending = [d['id'] for d in load('tools', 'privacy', 'live-data.yaml')['decisions'] if d['decided'] == 'DATE-PENDING']
        print(f"{len(doc['environments'])} dev/test environments, {len(doc['sets'])} sanitized sets built in their own zones, "
              f"and every live data approval current" + (f" ({', '.join(pending)} awaiting its decision date)" if pending else ''))
    elif cmd == 'build' and len(sys.argv) == 6:
        key = open(sys.argv[5], 'rb').read().strip()
        out = build(sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')), key)
        json.dump(out, open(sys.argv[4], 'w', encoding='utf-8'), indent=1)
        print(f'wrote {len(out)} sanitized records to {sys.argv[4]}')
    else:
        sys.exit(__doc__)
