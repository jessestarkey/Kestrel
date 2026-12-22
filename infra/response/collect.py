"""Plan the evidence collection for one target before a containment step. RS-2.3.1,
under IRP Section 4 and collection.yaml.

The evidence-collect step calls this with the target's name, its coverage class, and its
Defender device group. It answers with one of three decisions:
  collect   the playbook collects, and steps lists each capture in volatility order
  manual    the team in runs collects by hand, and steps lists what it collects
  refuse    nothing is collected from the target, and the reason says why
A Tier 0 or ungrouped host goes to the Tier 0 administrators, and every fleet asset in
the containment register goes to Fleet Operations, whatever class the request names.

Run: python infra/response/collect.py <name> <class> <device-group>
It prints the plan as JSON and exits 0 for collect, 3 for manual, and 4 for refuse.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EXIT = {'collect': 0, 'manual': 3, 'refuse': 4}
TIER0_GROUPS = {'KESTREL Tier 0', 'Ungrouped devices (default)'}
FLEET = 'Fleet and ground segment equipment'


def load(name):
    return yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))


def ordered(reg, cls):
    steps = reg['steps']
    out = []
    for s in sorted(cls.get('steps') or [], key=lambda k: steps[k]['order']):
        st = steps[s]
        step = {'order': st['order'], 'step': s, 'kind': st.get('kind', s), 'how': st['how']}
        if st.get('script') and cls.get('os'):
            step['script'] = st['script'][cls['os']]
        if s == 'memory-capture' and cls.get('os'):
            step['tool'] = reg['memory_tools'][cls['os']]['library_name']
        out.append(step)
    return out


def decide(name, cls_name, group, reg, containment):
    name = str(name or '').strip().lower()
    if not name:
        return {'decision': 'refuse', 'reason': 'The request names no target'}
    never = {str(n['what']).lower(): n['reason'] for n in reg.get('never') or []}
    if str(cls_name or '').lower() in never:
        return {'decision': 'refuse', 'target': name, 'reason': never[str(cls_name).lower()]}
    classes = {c['class']: c for c in reg.get('classes') or []}
    asset = next((a for a in containment.get('assets') or [] if str(a.get('asset', '')).lower() == name), None)
    if asset and asset.get('owner') == 'Fleet Operations':
        cls = classes[FLEET]
    elif group in TIER0_GROUPS or not group:
        cls = classes.get(cls_name) if str(cls_name).startswith('Tier 0') else None
        cls = cls or {'runs': 'Tier 0 administrators', 'steps': ['volatile-state', 'investigation-package', 'log-export'],
                      'reason': 'The host is Tier 0 or ungrouped, so no playbook reaches it and no memory is captured'}
        cls = dict(cls, runs='Tier 0 administrators')
    else:
        cls = classes.get(cls_name)
        if cls is None:
            return {'decision': 'manual', 'target': name, 'runs': 'The forensic responders',
                    'reason': f'{cls_name!r} is not a collection class, so a responder decides what to take', 'steps': []}
    out = {'decision': 'collect' if cls['runs'] == 'playbook' else 'manual', 'target': name, 'runs': cls['runs'],
           'steps': ordered(reg, cls)}
    for k in ('reason', 'when', 'how', 'platform_state'):
        if cls.get(k):
            out[k] = cls[k]
    return out


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    out = decide(sys.argv[1], sys.argv[2], sys.argv[3], load('collection.yaml'), load('containment.yaml'))
    print(json.dumps(out, indent=2))
    sys.exit(EXIT[out['decision']])
