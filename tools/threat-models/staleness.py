"""Find where the architecture has moved past its threat models. AP-2.20.1 and AP-2.20.2.

Diffing (AP-2.20.1). With --diff BASE HEAD, the check reads every fact staleness.yaml
watches from both trees: each data flow, interface, external connection, and agent's
tools and reach. Each tree is a folder or git:REF. A fact added, removed, or changed
touches every application whose terms it names, and touches an application directly
when one of its own interface files changes. When the change touches an application with
a model of record, and the same change leaves the model's folder untouched, it is a
divergence, recorded with its category and weight.

Alerting (AP-2.20.2). An application whose divergences in one change reach the threshold
gets a re-review item, and the check fails, so the merge waits for the model to be
updated or the PMO ISSE to review the change. Below the threshold, the divergences are
listed for the next review. Without --diff, the check confirms staleness.yaml covers every
register application with live terms, and gives a re-review item to every model whose
last design gate review is older than the interval on the demo clock.

The register and the models are only read, never changed. --items FILE writes the
re-review items as JSON, each naming the model, its owning team from its intake record,
and why.

Usage:
    python tools/threat-models/staleness.py [--root DIR] [--items FILE]
    python tools/threat-models/staleness.py --diff BASE HEAD [--root DIR] [--items FILE]
"""
import datetime, fnmatch, hashlib, json, os, re, subprocess, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]


def opt(name, n=1):
    if name not in args:
        return None
    i = args.index(name)
    return args[i + 1:i + 1 + n] if n > 1 else args[i + 1]


ROOT = os.path.abspath(opt('--root') or os.path.dirname(os.path.dirname(HERE)))
CFG = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'threat-models', 'staleness.yaml'), encoding='utf-8'))
CATEGORIES = ['data_flows', 'interfaces', 'external_connections', 'agent_tools']


class Tree:
    """A folder, or a git commit read with git show."""

    def __init__(self, spec):
        self.ref = spec[4:] if spec.startswith('git:') else None
        self.dir = None if self.ref else os.path.abspath(spec)

    def read(self, path):
        if self.ref:
            r = subprocess.run(['git', '-C', ROOT, 'show', f'{self.ref}:{path}'], capture_output=True)
            return r.stdout.decode('utf-8') if r.returncode == 0 else None
        p = os.path.join(self.dir, path)
        return open(p, encoding='utf-8').read() if os.path.isfile(p) else None

    def files(self, prefix):
        """Every file under prefix, with a hash of its content."""
        if self.ref:
            r = subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', self.ref, '--', prefix], capture_output=True, text=True)
            names = r.stdout.splitlines()
            blob = lambda n: subprocess.run(['git', '-C', ROOT, 'show', f'{self.ref}:{n}'], capture_output=True).stdout
        else:
            base = os.path.join(self.dir, prefix)
            names = [prefix] if os.path.isfile(base) else [os.path.relpath(os.path.join(d, f), self.dir).replace(os.sep, '/')
                                                            for d, _, fs in os.walk(base) for f in fs]
            blob = lambda n: open(os.path.join(self.dir, n), 'rb').read()
        # Line endings are ignored, since a checkout may convert them.
        return {n: hashlib.sha256(blob(n).replace(b'\r\n', b'\n')).hexdigest() for n in names}


def j(v):
    return json.dumps(v, sort_keys=True, default=str)


def facts(tree):
    """Every watched fact: key -> (category, value, text the terms are matched in)."""
    src, out = CFG['sources'], {}
    sd = tree.read(src['system_description']) or ''
    section = sd.split('\n## Data Flows', 1)[-1].split('\n## ', 1)[0]
    rows = {m.group(1): m.group(0).strip() for m in re.finditer(r'^\| (F\d+) \|.*$', section, re.M)}
    for f, row in rows.items():
        out[f'flow {f}'] = ('data_flows', row, row)
    fl = yaml.safe_load(tree.read(src['flows']) or '{}') or {}
    for spoke, s in (fl.get('spokes') or {}).items():
        for e in s.get('internal') or []:
            out[f"flow {spoke} {','.join(e['from'])}->{e['to']}"] = ('data_flows', j([e.get('ports'), e.get('serves')]), str(e.get('serves')))
        for a in s.get('apps') or []:
            text = f"{a.get('serves')} {a['name']} {a.get('manifest', '')}"
            out[f"app {spoke}/{a['name']}"] = ('data_flows', j([a.get('serves'), a.get('egress')]), text)
            out[f"ingress {spoke}/{a['name']}"] = ('interfaces', j(a.get('ingress')), text)
    for path in sorted(tree.files(src['apis'])):
        doc = yaml.safe_load(tree.read(path) or '{}') or {}
        out[f'api {os.path.basename(path)}'] = ('interfaces', tree.read(path), f"{os.path.basename(path)} {(doc.get('info') or {}).get('title', '')}")
    pe = yaml.safe_load(tree.read(src['private_endpoints']) or '{}') or {}
    for e in pe.get('endpoints') or []:
        out[f"endpoint {e['service']}"] = ('interfaces', j(e), j(e))
    ag = yaml.safe_load(tree.read(src['agreements']) or '{}') or {}
    for aid, a in (ag.get('agreements') or {}).items():
        keep = {k: a.get(k) for k in ('party', 'flows', 'rules', 'information', 'interfaces', 'status')}
        text = ' '.join([aid, j(keep)] + [rows.get(f, '') for f in a.get('flows') or []])
        out[f'agreement {aid}'] = ('external_connections', j(keep), text)
    uc = yaml.safe_load(tree.read(src['use_cases']) or '{}') or {}
    for u in uc.get('use_cases') or []:
        # Everything but its bookkeeping, so a new field such as its tools counts too.
        keep = {k: v for k, v in u.items() if k not in ('assessed', 'decision', 'status', 'sponsor', 'tier')}
        out[f"use case {u['id']}"] = ('agent_tools', j(keep), f"{u.get('name')} {u.get('intake')}")
    return out


def touches(app, text):
    return any(t.lower() in text.lower() for t in CFG['applications'][app].get('terms') or [])


def register(tree):
    return yaml.safe_load(tree.read('threat-models/register.yaml'))


def owner(entry, tree):
    rec = yaml.safe_load(tree.read(f"infra/jira/records/{entry['intake']}") or '{}') or {}
    return next((v['owning_team'] for v in rec.values() if isinstance(v, dict) and v.get('owning_team')), 'Program Office (PMO ISSE)')


errors, items = [], []
head = Tree(opt('--diff', 2)[1] if '--diff' in args else ROOT)
reg = register(head)
clock = datetime.date.fromisoformat(json.loads(head.read('tools/clock.json'))['as_of'])

if '--diff' in args:
    base = Tree(opt('--diff', 2)[0])
    bf, hf = facts(base), facts(head)
    changes = [(k, (hf.get(k) or bf.get(k))[0], ('added' if k not in bf else 'removed' if k not in hf else 'changed'),
                (bf.get(k) or ('', '', ''))[2] + ' ' + (hf.get(k) or ('', '', ''))[2])
               for k in sorted(set(bf) | set(hf)) if bf.get(k) != hf.get(k)]
    for e in reg['models']:
        app, conf = e['application'], CFG['applications'].get(e['application'], {'terms': [], 'paths': []})
        mine = [(k, cat, how) for k, cat, how, text in changes if touches(app, text)]
        for g in conf.get('paths') or []:
            top = g.split('*', 1)[0].rstrip('/')
            b, h = base.files(top), head.files(top)
            mine += [(f'file {p}', 'interfaces', 'changed') for p in sorted(set(b) | set(h)) if fnmatch.fnmatch(p, g) and b.get(p) != h.get(p)]
        if not mine:
            continue
        if e['status'] != 'modeled':
            print(f"{e['id']} {app}: {len(mine)} change(s), recorded for its model, due {e.get('due')}")
            continue
        folder = f"threat-models/{e['model']}"
        if base.files(folder) != head.files(folder):
            print(f"{e['id']} {app}: {len(mine)} change(s), and its model was updated with them")
            continue
        weight = sum(CFG['weights'][cat] for _, cat, _ in mine)
        for k, cat, how in mine:
            print(f"{e['id']} {app}: divergence, {cat} {how}: {k}")
        if weight >= CFG['threshold']:
            items.append({'model': e['id'], 'application': app, 'owner': owner(e, head), 'reason': 'divergence',
                          'detail': f"{len(mine)} change(s) weighing {weight}, at or over the threshold of {CFG['threshold']}, with the model untouched",
                          'divergences': [{'fact': k, 'category': cat, 'change': how} for k, cat, how in mine]})
        else:
            print(f"{e['id']} {app}: divergences weigh {weight}, under the threshold of {CFG['threshold']}, so they wait for its next review")
else:
    # The configuration covers every application, and every term still matches.
    hf = facts(head)
    apps = {e['application'] for e in reg['models']}
    for a in sorted(apps - set(CFG['applications'])):
        errors.append(f'{a}: is in the register, but staleness.yaml does not say how to find its changes')
    for a in sorted(set(CFG['applications']) - apps):
        errors.append(f'{a}: is in staleness.yaml, but not in the register')
    for a, conf in CFG['applications'].items():
        for t in conf.get('terms') or []:
            if not any(t.lower() in text.lower() for _, _, text in hf.values()):
                errors.append(f'{a}: its term {t!r} matches nothing in the watched sources')
        for g in conf.get('paths') or []:
            if not any(fnmatch.fnmatch(p, g) for p in head.files(g.split('*', 1)[0].rstrip('/'))):
                errors.append(f'{a}: its path {g} matches no file')
        if not conf.get('terms') and not conf.get('paths'):
            errors.append(f'{a}: names no term or path, so none of its changes can be found')
    if sorted(CFG.get('weights', {})) != sorted(CATEGORIES) or not CFG.get('threshold', 0) > 0 or not CFG.get('interval_days', 0) > 0:
        errors.append(f'staleness.yaml: needs a weight for each of {CATEGORIES}, a threshold, and an interval')
    # Age.
    for e in reg['models']:
        if e['status'] != 'modeled':
            continue
        last = e['gate']['date']
        last = last if isinstance(last, datetime.date) else datetime.date.fromisoformat(str(last))
        due = last + datetime.timedelta(days=CFG['interval_days'])
        if due <= clock:
            items.append({'model': e['id'], 'application': e['application'], 'owner': owner(e, head), 'reason': 'age',
                          'detail': f'last reviewed at its design gate on {last}, so its review fell due on {due}'})
        else:
            print(f"{e['id']} {e['application']}: reviewed {last}, next review due {due}")

for i in items:
    print(f"RE-REVIEW {i['model']} {i['application']}, owned by {i['owner']}: {i['detail']}")
if opt('--items'):
    json.dump({'as_of': str(clock), 'items': items}, open(opt('--items'), 'w', encoding='utf-8'), indent=1)
if errors:
    print('\n'.join(errors))
if errors or items:
    sys.exit(1)
print(f"{len(reg['models'])} register applications watched across {len(CATEGORIES)} categories, "
      f"and no model past its {CFG['interval_days']}-day interval or over the divergence threshold")
