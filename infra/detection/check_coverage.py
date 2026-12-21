"""Check KESTREL's standing statement of detection coverage. DE-1.1.2.

The rules:
  (1) Every technique the threat models name is listed: each ATT&CK, ATT&CK for ICS, and
      ATLAS technique cited by an engine rule that raised a finding in a design gate
      snapshot. A listed technique no model names says which source named it.
  (2) Every technique is covered, partial, or uncovered. A covered or partial one names
      what detects it, and every name is a native service in native.yaml or a Splunk
      detection. An uncovered one names nothing and says what is expected to cover it.
  (3) Every technique's basis is asserted or demonstrated, and a demonstrated one names
      the emulation record under evidence/ that showed it.
  (4) The list is reviewed each quarter. The latest review's counts match the list, and
      it is dated no later than the demo clock and within 100 days of it, unless it awaits
      its date.

Run from the repository root: python infra/detection/check_coverage.py [coverage.yaml]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TM = os.path.join(ROOT, 'threat-models')
STATUSES = ('covered', 'partial', 'uncovered')


def named_techniques():
    """Each technique a gate snapshot's findings cite, through the rule reference."""
    text = open(os.path.join(TM, 'docs', 'rule-reference.md'), encoding='utf-8').read()
    rules = {}
    for block in text.split('\n### ')[1:]:
        m = re.search(r'\*`([^`]+)`', block)
        if not m or '**References.**' not in block:
            continue
        refs = ' '.join(block.split('**References.**', 1)[1].split())
        rules[m.group(1)] = (set(re.findall(r'(?<![.\w])T1\d{3}(?:\.\d{3})?\b', refs))
                             | set(re.findall(r'AML\.T\d{4}(?:\.\d{3})?', refs))
                             | set(re.findall(r'for ICS (T0\d{3})', refs)))
    found = set()
    for f in glob.glob(os.path.join(TM, 'gate', '*.json')):
        for r in json.load(open(f, encoding='utf-8')).get('risks') or []:
            found |= rules.get(r.get('category'), set())
    return found


def check(reg):
    errors = []
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    native = {s['id'] for s in yaml.safe_load(open(os.path.join(HERE, 'native.yaml'), encoding='utf-8'))['services']}
    detections = set()
    for f in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')):
        detections |= {d['name'] for d in yaml.safe_load(open(f, encoding='utf-8'))['detections']}
    techs = reg.get('techniques') or {}
    # (1) Every named technique is listed.
    named = named_techniques()
    for t in sorted(named - set(techs)):
        errors.append(f'{t}: a threat model names it, but the coverage list does not')
    for t, v in techs.items():
        v = v or {}
        if not re.fullmatch(r'T1\d{3}(\.\d{3})?|T0\d{3}|AML\.T\d{4}(\.\d{3})?', str(t)):
            errors.append(f'{t}: is not an ATT&CK, ATT&CK for ICS, or ATLAS technique ID')
        if t not in named and not v.get('named_by'):
            errors.append(f'{t}: no threat model names it, so it says which source did')
        # (2) Status and what detects it.
        st, by = v.get('status'), v.get('by') or []
        if st not in STATUSES:
            errors.append(f'{t}: status must be one of {STATUSES}')
        elif st == 'uncovered':
            if by or not v.get('until'):
                errors.append(f'{t}: an uncovered technique names nothing and says what is expected to cover it')
        elif not by:
            errors.append(f'{t}: a {st} technique names what detects it')
        for b in by:
            if b not in native and b not in detections:
                errors.append(f'{t}: {b!r} is neither a native service nor a Splunk detection')
        # (3) Basis.
        if v.get('basis') == 'demonstrated':
            rec = v.get('validated_by') or ''
            if not rec.startswith('evidence/') or not os.path.exists(os.path.join(ROOT, rec)):
                errors.append(f'{t}: a demonstrated technique names its emulation record under evidence/')
        elif v.get('basis') != 'asserted':
            errors.append(f'{t}: basis must be asserted or demonstrated')
    # (4) The quarterly review.
    rv = reg.get('review') or {}
    reviews = rv.get('reviews') or []
    if rv.get('cadence') != 'quarterly' or not rv.get('by') or not reviews:
        errors.append('review: the list is reviewed each quarter, by a named team, with its reviews recorded')
    else:
        last = reviews[-1]
        counts = {s: sum(1 for v in techs.values() if (v or {}).get('status') == s) for s in STATUSES}
        if {s: last.get(s) for s in STATUSES} != counts:
            errors.append(f'review: the latest review counted {[last.get(s) for s in STATUSES]}, but the list holds {counts}')
        d = last.get('date')
        if d != 'DATE-PENDING' and (not isinstance(d, datetime.date) or d > clock or (clock - d).days > 100):
            errors.append('review: the latest review is dated no later than the demo clock and within 100 days of it')
    return errors, techs


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage.yaml')
    errs, techs = check(yaml.safe_load(open(path, encoding='utf-8')))
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    n = {s: sum(1 for v in techs.values() if v['status'] == s) for s in STATUSES}
    print(f"{len(techs)} techniques the threat models name: {n['covered']} covered, {n['partial']} partial, "
          f"{n['uncovered']} uncovered, each against detections that exist.")
