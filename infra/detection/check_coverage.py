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
  (5) Every uncovered technique belongs to one open gap, never two, and every technique a gap
      holds is in the list. Each gap names an owner from a KESTREL team, a closure kind, a
      plan, and a due date. An open gap is due after the demo clock and holds only
      uncovered techniques. A new-product gap names a native service that is held and
      lists the gap under closes. An acceptance names an entry in the program risk
      register. A closed gap has its closing date, and none of its techniques is still
      uncovered. DE-1.1.3.
  (6) The coverage dashboard reads the statement through the lookup render.py builds from
      it, and shows each technique's status, detections, basis, emulation record, and
      gap, and the open gaps' owners and due dates. DE-1.1.5.

Run from the repository root: python infra/detection/check_coverage.py [coverage.yaml] [dashboard.yaml]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TM = os.path.join(ROOT, 'threat-models')
STATUSES = ('covered', 'partial', 'uncovered')
CLOSURES = ('custom-rule', 'telemetry-source', 'new-product', 'acceptance')
TEAMS = ('Security Team', 'Platform Team', 'ML Team', 'Data Team', 'Fleet Operations', 'IT Operations', 'Program Office')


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


DASHBOARD = os.path.join(ROOT, 'infra', 'splunk', 'dashboards', 'detection-coverage.yaml')
SHOWN = ('status', 'detections', 'basis', 'validated_by', 'gap', 'gap_owner', 'gap_due')


def check_dashboard(path):
    if not os.path.exists(path):
        return ['dashboard: the detection coverage dashboard is missing']
    d = yaml.safe_load(open(path, encoding='utf-8'))
    searches = [p.get('search', '') for row in d.get('rows') or [] for p in row]
    errors = []
    if not searches or any('inputlookup kestrel_detection_coverage' not in s for s in searches):
        errors.append('dashboard: every panel reads the kestrel_detection_coverage lookup')
    text = ' '.join(searches)
    for f in SHOWN:
        if not re.search(rf'\b{f}\b', text):
            errors.append(f'dashboard: no panel shows {f}')
    return errors


def check(reg):
    errors = []
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    native_services = {s['id']: s for s in yaml.safe_load(open(os.path.join(HERE, 'native.yaml'), encoding='utf-8'))['services']}
    native = set(native_services)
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
    # (5) Addressing Detection Gaps.
    risks = {r['id'] for r in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8'))['risks']}
    held_by = {}
    for g in reg.get('gaps') or []:
        gid = g.get('id', '?')
        for t in g.get('techniques') or []:
            if t not in techs:
                errors.append(f'{gid}: {t} is not in the coverage list')
            if g.get('status') == 'open':
                held_by.setdefault(t, []).append(gid)
        if not str(g.get('owner', '')).startswith(TEAMS):
            errors.append(f'{gid}: its owner is not a KESTREL team')
        if g.get('closure') not in CLOSURES:
            errors.append(f'{gid}: closure must be one of {CLOSURES}')
        if not g.get('plan') or not g.get('techniques'):
            errors.append(f'{gid}: a gap names its techniques and its plan')
        if g.get('closure') == 'new-product':
            s = native_services.get(g.get('product'))
            if not s or not s.get('held') or gid not in (s.get('closes') or []):
                errors.append(f'{gid}: a new-product gap names a held native service that lists it under closes')
        if g.get('closure') == 'acceptance' and g.get('risk') not in risks:
            errors.append(f'{gid}: an accepted gap names its entry in the program risk register')
        due = g.get('due')
        if g.get('status') == 'open':
            if not isinstance(due, datetime.date) or due <= clock:
                errors.append(f'{gid}: an open gap is due after the demo clock')
            for t in g.get('techniques') or []:
                if (techs.get(t) or {}).get('status') != 'uncovered':
                    errors.append(f'{gid}: {t} is no longer uncovered, so the gap closes')
        elif g.get('status') == 'closed':
            if not g.get('closed'):
                errors.append(f'{gid}: a closed gap has its closing date')
            for t in g.get('techniques') or []:
                if (techs.get(t) or {}).get('status') == 'uncovered':
                    errors.append(f'{gid}: closed, but {t} is still uncovered')
        else:
            errors.append(f'{gid}: status must be open or closed')
    for t, v in techs.items():
        if (v or {}).get('status') == 'uncovered' and len(held_by.get(t, [])) != 1:
            errors.append(f'{t}: an uncovered technique belongs to one open gap, not {held_by.get(t, [])}')
    return errors, techs


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage.yaml')
    errs, techs = check(yaml.safe_load(open(path, encoding='utf-8')))
    errs += check_dashboard(sys.argv[2] if len(sys.argv) > 2 else DASHBOARD)
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    n = {s: sum(1 for v in techs.values() if v['status'] == s) for s in STATUSES}
    print(f"{len(techs)} techniques the threat models name: {n['covered']} covered, {n['partial']} partial, "
          f"{n['uncovered']} uncovered, each against detections that exist.")
