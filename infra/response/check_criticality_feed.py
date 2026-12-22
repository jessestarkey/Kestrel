"""Check that mission criticality reaches each incident's severity. RS-2.4.2, under IRP Section 2.

The criticality register rates each asset, Assets carries the rating as a tag, and three
consumers read it: Enterprise Security's asset lookup, which sets a finding's urgency, the
incident enrichment, which copies the rating onto the record, and the severity model,
which takes it as an input. The rules:
  (1) Every level the tagging framework allows maps to an Enterprise Security priority
      and to a severity floor for a confirmed compromise, and every rating in the
      criticality register is one of those levels.
  (2) The order holds in both maps. A more critical level never gets a lower priority or
      a less severe floor, and the top and bottom levels differ, so the rating changes
      the result rather than decorating it.
  (3) An asset with no rating scores the same everywhere: the lookup's default, the
      enrichment's on_missing note, and severity.py's default name one level, and that
      level is not the lowest, so an untracked asset is never scored lowest.
  (4) The enrichment reads the rating from Assets, the declaration rule names the
      levels, and the severity record keeps its inputs, so a responder can see the
      rating that set the severity.
  (5) IRP Section 2 states the default for an unrated asset.

Run from the repository root: python infra/response/check_criticality_feed.py
"""
import os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'inventory'))
import assets_export  # noqa: E402
import severity  # noqa: E402

ES_ORDER = ['low', 'medium', 'high', 'critical']


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def sources():
    return dict(
        levels=y('infra', 'inventory', 'tagging.yaml')['tags']['mission-criticality']['allowed'],
        register=y('infra', 'inventory', 'criticality.yaml'),
        priority=dict(assets_export.PRIORITY), unrated=assets_export.UNRATED,
        model=severity.load(), automation=y('infra', 'splunk', 'automation.yaml'),
        irp=open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read())


def check(s):
    errors = []
    levels, model = s['levels'], s['model']
    floors = model['inputs']['event']['compromise']
    # (1)
    for lv in levels:
        if lv not in s['priority']:
            errors.append(f'(1) {lv} has no Enterprise Security priority')
        if lv not in floors:
            errors.append(f'(1) {lv} has no severity floor for a confirmed compromise')
    rated = [(a.get('name'), a.get('rating')) for a in s['register'].get('systems') or []]
    rated += [(k, v['rating']) for k, v in (s['register'].get('stores') or {}).items() if 'rating' in v]
    for name, rating in rated:
        if rating not in levels:
            errors.append(f"(1) {name} is rated {rating!r}, which the tagging framework does not allow")
    if errors:
        return errors
    # (2) levels run most critical first.
    for hi, lo in zip(levels, levels[1:]):
        if ES_ORDER.index(s['priority'][hi]) < ES_ORDER.index(s['priority'][lo]):
            errors.append(f'(2) {hi} gets a lower Enterprise Security priority than {lo}')
        if floors[hi] > floors[lo]:
            errors.append(f'(2) {hi} gets a less severe floor than {lo}')
    if s['priority'][levels[0]] == s['priority'][levels[-1]] or floors[levels[0]] == floors[levels[-1]]:
        errors.append('(2) the top and bottom levels score the same, so the rating changes nothing')
    # (3)
    enr = (s['automation'].get('incidents') or {}).get('enrichment', {}).get('mission_criticality') or {}
    if s['unrated'] not in levels or s['unrated'] == levels[-1]:
        errors.append(f"(3) the lookup's default for an unrated asset, {s['unrated']}, is not a level above the lowest")
    if s['unrated'] not in str(enr.get('on_missing', '')):
        errors.append(f"(3) the enrichment's on_missing note does not name {s['unrated']}")
    blank = severity.score({'event': 'compromise', 'confidence': 'confirmed'}, model)['floors']['event']
    if blank != floors.get(s['unrated']):
        errors.append(f"(3) severity.py scores an unrated asset at floor {blank}, not {s['unrated']}'s")
    # (4)
    if 'Assets' not in str(enr.get('source', '')):
        errors.append('(4) the enrichment does not read mission criticality from Assets')
    declare = ' '.join((s['automation'].get('incidents') or {}).get('declare_when') or [])
    if not any(lv in declare for lv in levels):
        errors.append('(4) no declaration rule names a mission criticality level')
    if 'inputs' not in (model.get('record_fields') or {}):
        errors.append('(4) the severity record does not keep its inputs')
    # (5)
    if f"An asset with no rating is treated as {s['unrated']}" not in s['irp']:
        errors.append(f"(5) IRP Section 2 does not state that an unrated asset is treated as {s['unrated']}")
    return errors


if __name__ == '__main__':
    s = sources()
    errs = check(s)
    if errs:
        sys.exit('Criticality feed check failed:\n  ' + '\n  '.join(errs))
    print(f"Criticality feed: {len(s['levels'])} levels map to an Enterprise Security priority and a severity floor in order, "
          f"and an unrated asset scores as {s['unrated']} in the lookup, the enrichment, and the severity model")
