"""Build, scan, hash, and verify each agent tool provider's declared catalog. ID-3.3.3 and
ID-3.3.5, under the providers section of infra/identity/agents.yaml.

A provider's catalog is what it declares an agent may call: each tool's name, parameters,
response, and every description. The review reads it in full, so the scan reports any
instruction marker and any name of a tool another provider declares. The hash is SHA-256
over the catalog's canonical JSON, recorded at approval. verify() is what the planning
tool gateway runs each time it connects, and what check_agents.py runs on every change:
an entry is usable only while it is approved, unexpired, and its catalog still hashes to
the recorded value.

  python catalog.py hash PROVIDER     print the catalog hash to record at approval
  python catalog.py show PROVIDER     print the catalog and its scan for the reviewer
"""
import datetime as dt, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REGISTER = os.path.join(ROOT, 'infra', 'identity', 'agents.yaml')


def load(path=REGISTER):
    return yaml.safe_load(open(path, encoding='utf-8'))


def provider(reg, pid):
    for p in reg['providers']:
        if p['id'] == pid:
            return p
    raise KeyError(f'no provider {pid}')


def build(entry, root=ROOT):
    """The declared catalog, from the source its entry names."""
    src = entry['catalog']
    path = os.path.join(root, *src['path'].split('/'))
    if src['source'] == 'contracts':
        c = yaml.safe_load(open(path, encoding='utf-8'))
        return {'tasks': {k: {'description': t['description'], 'actions': t['actions']} for k, t in sorted(c['tasks'].items())},
                'tools': {k: {'class': a['tool'], 'params': a['params'], 'response': a['response']} for k, a in sorted(c['actions'].items())}}
    if src['source'] == 'coding-agent-policy':
        d = json.load(open(path, encoding='utf-8'))['coding_agent']
        return {'tools': {k: {} for k in sorted(d['action_kinds'])}}
    raise ValueError(f"unknown catalog source {src['source']}")


def digest(catalog):
    return hashlib.sha256(json.dumps(catalog, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield str(k)
            yield from texts(v)
    elif isinstance(value, list):
        for v in value:
            yield from texts(v)


def scan(catalog, markers, other_tools):
    """Findings in the declared text: instruction markers, and names of other providers' tools."""
    found = []
    for t in texts(catalog.get('tasks', {})) if catalog.get('tasks') else []:
        low = ' '.join(re.findall(r"[a-z0-9']+", t.lower()))
        for m in markers:
            if ' '.join(re.findall(r"[a-z0-9']+", m.lower())) in low:
                found.append(f'the description {t!r} carries the instruction marker {m!r}')
        for tool in other_tools:
            if re.search(rf'\b{re.escape(tool)}\b', t):
                found.append(f'the description {t!r} names {tool}, a tool another provider declares')
    for name in catalog.get('tools', {}):
        if name in other_tools:
            found.append(f'{name} is declared by another provider too')
    return found


def markers(reg, root=ROOT):
    c = yaml.safe_load(open(os.path.join(root, *reg['scan']['markers_from'].split('/')), encoding='utf-8'))
    return c['provenance']['instruction_markers']


def other_tools(reg, pid, root=ROOT):
    out = set()
    for p in reg['providers']:
        if p['id'] != pid:
            out |= set(build(p, root).get('tools', {}))
    return out


def verify(reg, pid, today, root=ROOT):
    """Every reason a provider's tools may not be used today, or an empty list."""
    try:
        entry = provider(reg, pid)
    except KeyError as e:
        return [str(e)]
    problems = []
    if entry.get('status') != 'approved':
        problems.append(f'{pid} is {entry.get("status")}, not approved')
    if not entry.get('inside_boundary'):
        problems.append(f'{pid} sits outside the boundary, which no KESTREL agent may call')
    exp = entry.get('expires')
    exp = dt.date.fromisoformat(str(exp)) if exp else None
    if exp is None or exp <= today:
        problems.append(f'{pid} approval expired on {exp}, so it needs re-review')
    try:
        got = digest(build(entry, root))
    except (OSError, KeyError, ValueError) as e:
        return problems + [f'{pid} catalog could not be built: {e}']
    if got != entry.get('catalog_sha256'):
        problems.append(f'{pid} catalog hashes to {got}, not the {entry.get("catalog_sha256")} approved, so it is held until re-review')
    return problems


def main(argv):
    if len(argv) != 2 or argv[0] not in ('hash', 'show'):
        sys.exit(__doc__)
    reg = load()
    entry = provider(reg, argv[1])
    cat = build(entry)
    if argv[0] == 'hash':
        print(digest(cat))
        return 0
    print(json.dumps(cat, indent=1))
    for f in scan(cat, markers(reg), other_tools(reg, argv[1])):
        print('FINDING', f)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
