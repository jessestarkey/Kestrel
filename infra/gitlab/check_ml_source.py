"""Check the protection of the ML source artifact class. AI-3.4.1 and AI-3.4.2.

The rules, from the AI-3.4 design and AISP Section 6:
  (1) Only the bundles the register lists for a group hold a role on it in the
      non-privileged access model, and no shared scope reaches it.
  (2) Each group is private, locked against sharing with other groups and against adding
      members project by project, and the top-level group stops forks leaving it. The
      instance default keeps new projects private.
  (3) Every repository of the class sits in a listed group and names the models it
      builds, each a model in the AI/ML use case inventory.
  (4) Every place a copy lands is encrypted at rest by a policy initiative or a
      customer-managed key that exists. Only a performer laptop may rest instead on the
      performer's own controls.
  (5) The membership review is semi-annual, and is not overdue.
  (6) Every detection the register names exists, and its search covers every group.

Run from the repository root: python infra/gitlab/check_ml_source.py [ml-source.yaml]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ml-source.yaml')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def slug(team):
    return team.lower().replace(' ', '-')


def check():
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    nonpriv = load('infra', 'identity', 'non-privileged.yaml')
    bundles = {b['id']: b for b in load('infra', 'identity', 'entitlements.yaml')['bundles']}
    errors = []
    groups = {g['path']: g for g in reg.get('groups') or []}

    # (1) Who reaches each group, expanding a per-team bundle into one grant per team.
    reach = {p: set() for p in groups}
    for g in nonpriv['grants']:
        teams = bundles.get(g['bundle'], {}).get('per_team') if g.get('per_team') else [None]
        for r in g.get('roles') or []:
            if r.get('platform') != 'gitlab':
                continue
            for team in teams or [None]:
                scope = r['scope'].replace('{team}', slug(team)) if team else r['scope']
                path = scope.split(':', 1)[1]
                for gp in groups:
                    if path == gp or path.startswith(gp + '/'):
                        reach[gp].add((g['bundle'], team, r['role']))
    for gp, g in groups.items():
        want = {(p['bundle'], p.get('team'), p['role']) for p in g.get('population') or []}
        if reach[gp] != want:
            errors.append(f'(1) {gp}: reached by {sorted(map(str, reach[gp] - want))} beyond its population, '
                          f'and missing {sorted(map(str, want - reach[gp]))}')
        if any(s.split(':', 1)[1] == gp or s.split(':', 1)[1].startswith(gp + '/') for s in nonpriv.get('shared_scopes') or [] if s.startswith('gitlab:')):
            errors.append(f'(1) {gp}: a shared scope reaches it')

        # (2)
        if g.get('visibility') != 'private' or g.get('share_with_group_lock') is not True or g.get('membership_lock') is not True:
            errors.append(f'(2) {gp}: the group is private, with share_with_group_lock and membership_lock set')
    top = reg.get('top_level') or {}
    if top.get('prevent_forking_outside_group') is not True or not all(p.startswith(top.get('group', '') + '/') for p in groups):
        errors.append('(2) the top-level group stops forks leaving it, and every group sits under it')
    gl = nonpriv['default_permissions']['gitlab']
    if gl.get('default_project_visibility') != 'private' or 'public' not in (gl.get('restricted_visibility_levels') or []):
        errors.append('(2) the instance default keeps new projects private and forbids public ones')

    # (3)
    models = set(load('tools', 'ai', 'use-cases.yaml')['models'])
    for p in reg.get('projects') or []:
        if not any(p['path'].startswith(gp + '/') for gp in groups):
            errors.append(f"(3) {p['path']}: not in a listed group")
        if not p.get('holds') or not p.get('models') or set(p['models']) - models:
            errors.append(f"(3) {p['path']}: names what it holds and the inventory's models it builds")

    # (4)
    keys = {f"{k['spoke']}/{k['name']}" for k in load('infra', 'crypto', 'keys', 'cmk-register.yaml')['keys']}
    for c in reg.get('copies') or []:
        e = c.get('encrypted_by') or {}
        if e.get('initiative'):
            ok = os.path.exists(os.path.join(ROOT, 'infra', 'policy', 'azure', 'initiatives', e['initiative'] + '.json'))
        elif e.get('key'):
            ok = e['key'] in keys
        else:
            # Only a performer laptop rests on the performer's own controls.
            ok = bool(e.get('performer')) and 'laptop' in c.get('where', '')
        if not ok:
            errors.append(f"(4) {c.get('where')}: names no encryption that exists")

    # (5)
    rv = reg.get('review') or {}
    held = sorted(day(r['date']) for r in rv.get('reviews') or [])
    if rv.get('cadence') != 'Periodic (Semi-Annual)':
        errors.append('(5) the membership review is semi-annual')
    elif (held and (clock - held[-1]).days > 184) or (not held and day(rv['first_due']) < clock):
        errors.append('(5) the membership review is overdue')

    # (6)
    det = {d['name']: d for d in load('infra', 'splunk', 'detections', 'ml-source.yaml')['detections']}
    for name in (reg.get('monitoring') or {}).get('detections') or []:
        d = det.get(name)
        if not d:
            errors.append(f'(6) no detection named {name}')
        elif not all(gp in d['search'] for gp in groups):
            errors.append(f'(6) {name}: its search does not cover every group')
    return errors


if __name__ == '__main__':
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    n = len(reg['groups'])
    print(f"ML source: {len(reg['projects'])} repositories in {n} locked group{'s' if n != 1 else ''}, reached only by their populations, "
          'encrypted wherever a copy lands, and watched for bulk clone, export, and exposure')
