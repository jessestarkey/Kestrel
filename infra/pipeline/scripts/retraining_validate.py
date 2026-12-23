"""Validate each retraining record against the schema of the model version it corrects.
AI-7.2.1, under the content_validation section of infra/pipeline/retraining.yaml.

A record is admitted only when every field the schema names is present, of its type, and
inside its range or vocabulary, and when the record carries no field the schema does not
name. A record that fails is rejected with every reason, never repaired: nothing is
clipped, defaulted, or relabeled. A record for a model version other than the schema's is
rejected too, so a window spanning a model change cannot mix two vocabularies.

  python retraining_validate.py SCHEMA_ID RECORDS.json [MANIFEST.json] --out RESULT.json

RECORDS is a JSON list of records in one of the schema's formats. MANIFEST is the
certified model's tensor manifest from its AI-BOM, {"name": {"shape": [..], "dtype": ..}},
needed only for federated updates. Exits 1 when any record is rejected, so the job's
rejections are reviewed, while the admitted records still go on to the screen.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(os.path.dirname(HERE), 'retraining.yaml')
VERSION = re.compile(r'^\d+\.\d+\.\d+$')


def load(path=REG):
    return yaml.safe_load(open(path, encoding='utf-8'))


def schema(reg, sid):
    for s in reg['content_validation']['schemas']:
        if s['id'] == sid:
            return s
    raise KeyError(f'no schema {sid}')


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def field_problems(name, spec, value, sch, manifest):
    t = spec['type']
    if t == 'id':
        return [] if isinstance(value, str) and re.fullmatch(spec['pattern'], value) else [f'{name} does not match {spec["pattern"]}']
    if t == 'version':
        return [] if isinstance(value, str) and VERSION.match(value) else [f'{name} is not a version']
    if t == 'enum':
        return [] if value in spec['values'] else [f'{name} {value!r} is not one of {spec["values"]}']
    if t == 'label':
        return [] if value in sch['labels'] else [f'{name} {value!r} is not in the label vocabulary of {sch["model"]} {sch["model_version"]}']
    if t == 'number':
        return [] if is_number(value) and spec['min'] <= value <= spec['max'] else [f'{name} {value!r} is outside {spec["min"]} to {spec["max"]}']
    if t == 'integer':
        ok = isinstance(value, int) and not isinstance(value, bool) and spec['min'] <= value <= spec['max']
        return [] if ok else [f'{name} {value!r} is outside {spec["min"]} to {spec["max"]}']
    if t == 'box':
        # A normalized box: x, y, width, height, each from 0 to 1, inside the frame.
        if not (isinstance(value, list) and len(value) == 4 and all(is_number(v) for v in value)):
            return [f'{name} is not four numbers']
        x, y, w, h = value
        if min(value) < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            return [f'{name} {value} is not a box inside the frame']
        return []
    if t == 'tensors':
        return tensor_problems(name, value, sch, manifest)
    return [f'{name} has an unknown type {t}']


def tensor_problems(name, value, sch, manifest):
    if manifest is None:
        return [f'{name} cannot be checked without the certified model manifest']
    if not isinstance(value, dict):
        return [f'{name} is not a map of tensors']
    out = []
    if set(value) != set(manifest):
        out.append(f'{name} layers differ from the certified model: missing {sorted(set(manifest) - set(value))}, extra {sorted(set(value) - set(manifest))}')
    for layer, t in sorted(value.items()):
        want = manifest.get(layer)
        if not want or not isinstance(t, dict):
            continue
        if t.get('shape') != want['shape'] or t.get('dtype') != sch['dtype']:
            out.append(f'{name} {layer} is {t.get("dtype")} {t.get("shape")}, not {sch["dtype"]} {want["shape"]}')
        if not t.get('finite', False):
            out.append(f'{name} {layer} holds a value that is not finite')
    return out


def validate(sch, record, manifest=None):
    """Every reason a record fails its schema, or an empty list."""
    if not isinstance(record, dict):
        return ['the record is not an object']
    problems = []
    if record.get('format') not in sch['formats']:
        problems.append(f'format {record.get("format")!r} is not one of {sch["formats"]}')
    if record.get('model') != sch['model']:
        problems.append(f'model {record.get("model")!r} is not {sch["model"]}')
    if record.get('model_version') != sch['model_version']:
        problems.append(f'model version {record.get("model_version")!r} is not the {sch["model_version"]} this schema was written for')
    fields = sch['fields']
    extra = sorted(set(record) - set(fields) - {'format', 'model', 'id'})
    if extra:
        problems.append(f'fields the schema does not name: {extra}')
    for name, spec in fields.items():
        if name not in record:
            if spec.get('required'):
                problems.append(f'{name} is missing')
            continue
        if name != 'model_version':
            problems += field_problems(name, spec, record[name], sch, manifest)
    return problems


def run(sch, records, manifest=None):
    admitted, rejected = [], []
    for i, r in enumerate(records):
        p = validate(sch, r, manifest)
        if p:
            rejected.append({'record': r.get('id', i) if isinstance(r, dict) else i, 'reasons': p})
        else:
            admitted.append(r)
    return {'schema': sch['id'], 'model_version': sch['model_version'], 'admitted': admitted, 'rejected': rejected}


def main(argv):
    if '--out' not in argv:
        sys.exit(__doc__)
    i = argv.index('--out')
    args, out = argv[:i], argv[i + 1]
    if len(args) not in (2, 3):
        sys.exit(__doc__)
    sch = schema(load(), args[0])
    records = json.load(open(args[1], encoding='utf-8'))
    manifest = json.load(open(args[2], encoding='utf-8')) if len(args) == 3 else None
    result = run(sch, records, manifest)
    json.dump(result, open(out, 'w', encoding='utf-8'), indent=1)
    for r in result['rejected']:
        print(f"REJECTED {r['record']}: {'; '.join(r['reasons'])}")
    print(f"{len(result['admitted'])} admitted, {len(result['rejected'])} rejected against {sch['id']} {sch['model_version']}")
    return 1 if result['rejected'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
