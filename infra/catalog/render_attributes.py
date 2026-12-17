"""Write the policy's copy of the attribute schema. DA-1.2.1 and DA-1.2.4.

The data access policy in infra/policy/abac reads infra/policy/abac/schema/data.json as
data.schema. It holds the label key each resource attribute is read from, which is the
classification-to-attribute mapping, and every attribute's permitted values, so the
policy refuses a value the schema does not admit. Values that come from another
register (the owning teams, the affiliations, the network places, the source feeds) are
resolved here, so the policy and the registers cannot drift apart.

Run from the repository root: python infra/catalog/render_attributes.py [--check]
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'infra', 'policy', 'abac', 'schema', 'data.json')
sys.path.insert(0, os.path.join(ROOT, 'infra', 'splunk'))


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def resolve(values, labels, enrollment):
    """An attribute's permitted values, following a reference to another register."""
    if isinstance(values, list):
        return values
    if isinstance(values, dict) and 'from_label' in values:
        return labels['keys'][values['from_label']]['values']
    if isinstance(values, dict) and 'from_enrollment' in values:
        return [s['id'] for s in enrollment['marking'][values['from_enrollment']]]
    if isinstance(values, dict) and 'from_network' in values:
        from render import network_places
        return sorted(p['segment'] for p in network_places())
    return None


def build(schema=None, labels=None, enrollment=None):
    schema = schema or load('infra', 'catalog', 'attributes.yaml')
    labels = labels or load('infra', 'catalog', 'labels.yaml')
    enrollment = enrollment or load('infra', 'identity', 'enrollment.yaml')
    values = {}
    for kind in ('subject', 'environment'):
        for a, spec in schema[kind].items():
            v = resolve(spec.get('values'), labels, enrollment)
            if v is not None:
                values[f'{kind}.{a}'] = v
    for a, spec in schema['resource'].items():
        v = labels['keys'][spec['label']]['values']
        if a == 'info_type':
            v = [str(n) for n in range(1, len(labels['rows']) + 1)]
        if a == 'source':
            v = sorted(f['id'] for f in load('infra', 'catalog', 'feeds.yaml')['feeds'])
        if isinstance(v, list):
            values[f'resource.{a}'] = v
    values['action'] = schema['action']['values']
    return {
        'version': schema['version'],
        'label_keys': {spec['label']: a for a, spec in schema['resource'].items()},
        'required_labels': sorted(k for k, v in labels['keys'].items() if v.get('required')),
        'values': values,
    }


if __name__ == '__main__':
    text = json.dumps(build(), indent=2, sort_keys=True) + '\n'
    if '--check' in sys.argv:
        if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
            sys.exit('infra/policy/abac/schema/data.json is out of date; run python infra/catalog/render_attributes.py')
        print('the policy schema matches attributes.yaml')
    else:
        open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
        print(f'wrote {os.path.relpath(OUT, ROOT)}')
