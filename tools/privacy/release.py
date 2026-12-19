"""Decide and apply de-identification for datasets KESTREL releases. DA-1.7.1.

Three commands:
  check          holds release.yaml to the label set and the privacy requirements
  gate MANIFEST  decides one release manifest (JSON) against release.yaml
  text FILE      de-identifies a text file with Presidio, as the text rules set

The check's rules:
  (1) Every CCSD row in the label set has exactly one tier. A releasable tier names a
      technique for each part of the data, and a row with no technique is not released.
      A tier that is not releasable says why.
  (2) A technique either points to a category in requirements.yaml whose technique is
      not none, or states an allowed technique with parameters and a utility floor.
  (3) A releasable row whose labels carry General Privacy has a technique for its
      imagery or text of people, drawn from the approved categories.
  (4) Every recorded release passes the gate.

The gate refuses a release when any of these fail: (a) each row is releasable, (b) the
techniques applied are exactly the tier's, (c) the basis for disclosure is recorded, (d)
a re-identification test is filed, (e) provenance verified at the partner-release point,
and (f) the privacy officer and the foreign disclosure officer approved before release.

Run from the repository root: python tools/privacy/release.py check [release.yaml]
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TECHNIQUES = {'removal-masking', 'generalization', 'differential-privacy', 'blurring-cropping'}


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def resolved(tech, categories):
    """A tier technique with any as_category reference filled in from requirements.yaml."""
    if 'as_category' in tech:
        c = categories.get(tech['as_category'])
        if not c:
            return None
        return {'applies_to': tech['applies_to'], 'technique': c['technique'], 'parameters': c.get('parameters'),
                'utility_floor': c.get('utility_floor'), 'category': c['id']}
    return dict(tech)


def gate(manifest, rel, categories):
    """The reasons to refuse a release manifest. An empty list allows it."""
    tiers = {t['row']: t for t in rel['tiers']}
    out = []
    for row in manifest.get('rows') or []:
        t = tiers.get(row)
        if not t or not t.get('releasable'):
            out.append(f'row {row} is not releasable as a dataset')
            continue
        want = {(x['applies_to'], x['technique']) for x in (resolved(y, categories) for y in t['techniques']) if x}
        got = {(a.get('applies_to'), a.get('technique')) for a in manifest.get('applied') or [] if a.get('row') == row}
        if want != got:
            out.append(f'row {row}: the techniques applied are not the ones its tier sets')
    if not manifest.get('rows'):
        out.append('the manifest names no rows')
    if not manifest.get('basis'):
        out.append('the basis for disclosure is not recorded')
    test = str(manifest.get('reid_test', ''))
    if not test.startswith(rel['reid_test_evidence']) or not os.path.exists(os.path.join(ROOT, test)):
        out.append('no re-identification test is filed')
    if manifest.get('provenance') != 'verified':
        out.append(f"provenance was not verified at the {rel['consumption_point']} point")
    released = manifest.get('released')
    roles = {a.get('role'): a for a in manifest.get('approvals') or []}
    for role in rel['approvers']:
        a = roles.get(role)
        if not a or not a.get('by') or not a.get('date') or (released and str(a['date']) > str(released)):
            out.append(f'the {role.lower()} did not approve before release')
    return out


def check(rel, labels, categories):
    errors = []
    rows = [t.get('row') for t in rel['tiers']]
    if sorted(rows) != sorted(labels) or len(rows) != len(set(rows)):
        errors.append('every CCSD row in the label set has exactly one tier')
    for t in rel['tiers']:
        r = t.get('row')
        if not t.get('releasable'):
            if not t.get('reason') or t.get('techniques'):
                errors.append(f'row {r}: a row that is not releasable says why and names no technique')
            continue
        if not t.get('techniques'):
            errors.append(f'row {r}: a releasable row names its techniques')
        for tech in t.get('techniques') or []:
            x = resolved(tech, categories)
            if x is None:
                errors.append(f"row {r}: {tech.get('as_category')} is not a category in the privacy requirements")
            elif x['technique'] not in TECHNIQUES:
                errors.append(f"row {r}: {tech['applies_to']} needs a de-identification technique, not {x['technique']}")
            elif not x.get('parameters') or not x.get('utility_floor'):
                errors.append(f"row {r}: {tech['applies_to']} states its parameters and utility floor")
        if 'General Privacy' in labels.get(r, {}).get('categories', []):
            if not any('as_category' in tech and categories.get(tech['as_category'], {}).get('personal') for tech in t.get('techniques') or []):
                errors.append(f'row {r}: a row holding personal information uses an approved technique for people')
    for m in rel.get('releases') or []:
        for why in gate(m, rel, categories):
            errors.append(f"{m.get('id')}: {why}")
    return errors


def deidentify(text, rel):
    """Replace every entity Presidio finds at its threshold with its entity type."""
    from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
    from presidio_analyzer.nlp_engine import NlpEngineProvider
    from presidio_anonymizer import AnonymizerEngine
    from presidio_anonymizer.entities import OperatorConfig
    t = rel['text']
    nlp = NlpEngineProvider(nlp_configuration={'nlp_engine_name': 'spacy', 'models': [{'lang_code': 'en', 'model_name': t['model']}]}).create_engine()
    registry = RecognizerRegistry()
    registry.load_predefined_recognizers(nlp_engine=nlp)
    registry.add_recognizers_from_yaml(os.path.join(ROOT, t['recognizers']))
    analyzer = AnalyzerEngine(nlp_engine=nlp, registry=registry)
    floor = {e: t.get('thresholds', {}).get(e, t['threshold']) for e in t['entities']}
    found = [r for r in analyzer.analyze(text=text, language='en', entities=t['entities'], score_threshold=min(floor.values()))
             if r.score >= floor[r.entity_type]]
    ops = {e: OperatorConfig(t['operator']) for e in t['entities']}
    return AnonymizerEngine().anonymize(text=text, analyzer_results=found, operators=ops).text


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] not in ('check', 'gate', 'text'):
        sys.exit(__doc__)
    rel_path = args[1] if args[0] == 'check' and len(args) > 1 else os.path.join(HERE, 'release.yaml')
    rel = yaml.safe_load(open(rel_path, encoding='utf-8'))
    req = load('tools', 'privacy', 'requirements.yaml')
    categories = {c['id']: c for c in req['categories']}
    if args[0] == 'check':
        errors = check(rel, load('infra', 'catalog', 'labels.yaml')['rows'], categories)
        if errors:
            print('\n'.join(errors))
            sys.exit(1)
        n = sum(bool(t.get('releasable')) for t in rel['tiers'])
        print(f"Release tiers: {len(rel['tiers'])} CCSD rows decided, {n} releasable with their techniques and utility floors, "
              f"{len(rel.get('releases') or [])} releases recorded, each passing the gate")
    elif args[0] == 'gate':
        why = gate(json.load(open(args[1], encoding='utf-8')), rel, categories)
        print('\n'.join(why) if why else 'allowed')
        sys.exit(1 if why else 0)
    else:
        sys.stdout.write(deidentify(open(args[1], encoding='utf-8').read(), rel))
