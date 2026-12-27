"""Prove staleness.py finds unmodeled changes and stale models, on copies. AP-2.20.1 and AP-2.20.2.

Each case copies the watched sources, the register, and the models into a base and a
head folder, edits the head, and runs the check. The register and the models are never
written by the check, which each case confirms by hashing them before and after.
Run from the repository root: python tools/threat-models/test_staleness.py
"""
import datetime, hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COPY = ['tools/threat-models/staleness.yaml', 'threat-models/register.yaml', 'threat-models/models', 'docs/01-system-description.md',
        'infra/network/flows.yaml', 'infra/network/apis', 'infra/network/private-endpoints.yaml', 'tools/interconnections/agreements.yaml',
        'tools/ai/use-cases.yaml', 'infra/jira/records', 'tools/clock.json', 'infra/kubernetes/confluence', 'infra/kubernetes/dependency-track',
        'infra/crypto/pki', 'infra/network/panorama', 'infra/ansible/roles/service_exports/tasks/aap.yml', 'infra/ansible/inventories']
SCRIPT = os.path.join(HERE, 'staleness.py')


def tree(dst):
    for rel in COPY:
        src, out = os.path.join(ROOT, rel), os.path.join(dst, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        (shutil.copytree if os.path.isdir(src) else shutil.copyfile)(src, out)


def edit(root, rel, old, new):
    p = os.path.join(root, rel)
    text = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    assert text.count(old) == 1, f'{rel}: the case no longer matches {old[:60]!r}'
    open(p, 'w', encoding='utf-8').write(text.replace(old, new))


def model_coding_agent(root):
    """Give TM-011 the shape the modeled entries take, unless the register already has it."""
    p = os.path.join(root, 'threat-models', 'register.yaml')
    text = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    start = text.index('  - id: TM-011')
    end = text.index('  - id: TM-012')
    entry = text[start:end]
    if 'status: modeled' in entry:
        return
    due = [line for line in entry.splitlines() if line.strip().startswith('due:')][0]
    new = entry.replace('status: pending', 'status: modeled\n    model: models/modular-apps-repo/coding-agent').replace(
        due, '    gate:\n      reviewer: Jordan Ellery\n      date: 2028-07-15\n      snapshot: gate/TM-011-coding-agent.json\n      decision: cleared\n      open: []')
    open(p, 'w', encoding='utf-8').write(text[:start] + new + text[end:])
    shutil.copytree(os.path.join(root, 'threat-models', 'models', 'modular-apps-repo', 'confluence'),
                    os.path.join(root, 'threat-models', 'models', 'modular-apps-repo', 'coding-agent'))


def pending_coding_agent(root):
    """Return TM-011 to the pending shape it had before its model, due on its old date."""
    p = os.path.join(root, 'threat-models', 'register.yaml')
    text = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    start = text.index('  - id: TM-011')
    end = text.index('  - id: TM-012')
    entry = ('  - id: TM-011\n    application: Coding agent\n    intake: ai-coding-agent.yaml\n    rigor: data-flow\n'
             '    status: pending\n    due: 2028-07-31\n\n')
    open(p, 'w', encoding='utf-8').write(text[:start] + entry + text[end:])


CLOCK_LINE = '"as_of": "' + json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'] + '"'
# TM-011's last gate review, read from the register so the case survives each re-review.
_TM011 = open(os.path.join(ROOT, 'threat-models', 'register.yaml'), encoding='utf-8').read().split('  - id: TM-011', 1)[1]
TM011_REVIEWED = datetime.date.fromisoformat(_TM011.split('      date: ', 1)[1][:10])
# TM-001's last gate review, read the same way, so the age case follows each re-review.
_TM001 = open(os.path.join(ROOT, 'threat-models', 'register.yaml'), encoding='utf-8').read().split('  - id: TM-001', 1)[1]
TM001_REVIEWED = datetime.date.fromisoformat(_TM001.split('      date: ', 1)[1][:10])
TM001_STALE = str(TM001_REVIEWED + datetime.timedelta(days=366))
AGREEMENT = ('agreements:\n', 'agreements:\n  wiki-mirror:\n    party: A partner wiki host\n    flows: []\n    rules: []\n'
             '    information: A mirror of the Documentation platform for partner readers\n    interfaces: TLS from Confluence\n    status: draft\n')
CONFLUENCE_EGRESS = ('          - { to: private-endpoints, ports: [nfs] }\n          - { to: recovery-keys, ports: [ssl] }\n', '          - { to: private-endpoints, ports: [nfs] }\n          - { to: recovery-keys, ports: [ssl] }\n          - { to: mt1-prod, ports: [app] }\n')
CONFLUENCE_INGRESS = ('        ingress: [gateway, service-desk, gitlab-runners]', '        ingress: [gateway, service-desk, gitlab-runners, coding-agent]')
MODEL_EDIT = ('threat-models/models/modular-apps-repo/confluence/06-boundaries.yml', None)

# name: (head edits, expect exit 1, text expected in the output)
DIFF_CASES = {
    'a new external connection with the model untouched': ([('tools/interconnections/agreements.yaml',) + AGREEMENT], True, 'RE-REVIEW TM-001 Confluence, owned by Platform Team'),
    'the same connection with the model updated': ([('tools/interconnections/agreements.yaml',) + AGREEMENT, 'model'], False, 'its model was updated with them'),
    'one internal flow, under the threshold': ([('infra/network/flows.yaml',) + CONFLUENCE_EGRESS], False, 'under the threshold of 3'),
    'an interface and a flow, at the threshold': ([('infra/network/flows.yaml',) + CONFLUENCE_EGRESS, ('infra/network/flows.yaml',) + CONFLUENCE_INGRESS], True, 'weighing 3, at or over the threshold'),
    "a change to Confluence's own interface files": (['confluence-file'], False, 'divergence, interfaces changed: file infra/kubernetes/confluence/'),
    "a modeled agent's tools changed": (['coding-agent', ('tools/ai/use-cases.yaml', 'name: Coding agent\n', 'name: Coding agent\n    tools: [shell, merge-request-write]\n')], True, 'RE-REVIEW TM-011 Coding agent'),
    "a pending application's change is only recorded": (['pending-coding-agent', ('tools/ai/use-cases.yaml', 'name: Coding agent\n', 'name: Coding agent\n    tools: [shell]\n')], False, 'recorded for its model, due 2028-07-31'),
}
# name: (edits to the one tree, expect exit 1, text expected)
CHECK_CASES = {
    'a model past its interval': ([('tools/clock.json', CLOCK_LINE, f'"as_of": "{TM001_STALE}"')], True, f'RE-REVIEW TM-001 Confluence, owned by Platform Team: last reviewed at its design gate on {TM001_REVIEWED}'),
    "Lane E's shape, reviewed recently": (['coding-agent'], False, f'TM-011 Coding agent: reviewed {TM011_REVIEWED}, next review due {TM011_REVIEWED + datetime.timedelta(days=365)}'),
    'a register application not configured': ([('tools/threat-models/staleness.yaml', '  Pomerium Enterprise:\n    terms: [Identity-aware access proxy]\n', '')], True, 'staleness.yaml does not say how to find its changes'),
    'a term that matches nothing': ([('tools/threat-models/staleness.yaml', 'terms: [Coding agent]', 'terms: [Code assistant]')], True, "its term 'Code assistant' matches nothing"),
    'a path that matches nothing': ([('tools/threat-models/staleness.yaml', 'paths: [infra/network/panorama/**]', 'paths: [infra/network/panoramas/**]')], True, 'matches no file'),
    'a category with no weight': ([('tools/threat-models/staleness.yaml', '  agent_tools: 3\n', '')], True, 'needs a weight for each of'),
}


def apply(root, edits):
    for e in edits:
        if e == 'model':
            p = os.path.join(root, MODEL_EDIT[0])
            open(p, 'a', encoding='utf-8').write('# Reviewed with the new connection.\n')
        elif e == 'coding-agent':
            model_coding_agent(root)
        elif e == 'pending-coding-agent':
            pending_coding_agent(root)
        elif e == 'confluence-file':
            d = os.path.join(root, 'infra', 'kubernetes', 'confluence')
            open(os.path.join(d, sorted(os.listdir(d))[0]), 'a', encoding='utf-8').write('# changed\n')
        else:
            edit(root, *e)


def guarded(root):
    h = hashlib.sha256()
    for d, _, fs in sorted(os.walk(os.path.join(root, 'threat-models'))):
        for f in sorted(fs):
            h.update(open(os.path.join(d, f), 'rb').read())
    return h.hexdigest()


failed = []
for name, (edits, fails, expect) in DIFF_CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        base, head = os.path.join(tmp, 'base'), os.path.join(tmp, 'head')
        tree(base)
        tree(head)
        if 'coding-agent' in edits:
            model_coding_agent(base)
            model_coding_agent(head)
            edits = [e for e in edits if e != 'coding-agent']
        apply(head, edits)
        before = guarded(head), guarded(base)
        items = os.path.join(tmp, 'items.json')
        r = subprocess.run([sys.executable, SCRIPT, '--root', head, '--diff', base, head, '--items', items], capture_output=True, text=True)
        ok = (r.returncode != 0) == fails and expect in r.stdout and before == (guarded(head), guarded(base))
        if ok and fails:
            ok = json.load(open(items))['items'][0]['reason'] == 'divergence'
    failed += [] if ok else [name]
    print(f"{'ok' if ok else 'WRONG'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
for name, (edits, fails, expect) in CHECK_CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        tree(tmp)
        apply(tmp, edits)
        before = guarded(tmp)
        r = subprocess.run([sys.executable, SCRIPT, '--root', tmp], capture_output=True, text=True)
        ok = (r.returncode != 0) == fails and expect in r.stdout and before == guarded(tmp)
    failed += [] if ok else [name]
    print(f"{'ok' if ok else 'WRONG'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} cases went wrong')
print(f'{len(DIFF_CASES)} changes and {len(CHECK_CASES)} register states judged as expected, with the register and models never written')
