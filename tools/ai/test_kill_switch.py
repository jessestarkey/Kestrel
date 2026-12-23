"""Prove the rollback, kill switch, and snapshot tools follow their rules, and that
check_kill_switch.py rejects registers that break its rules. AI-8.14.1 to AI-8.14.3.

The tool cases run on invented model versions dated in 2099 and on temporary files, so no
case depends on the demo clock or on a certified version existing. Each check case copies
the register, the AISP, and the gateway root's main.tf into a temporary folder, edits one,
and runs the check on the copies.
Run from the repository root: python tools/ai/test_kill_switch.py
"""
import copy, json, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import agent_snapshot, kill_switch, rollback  # noqa: E402

CHECK = os.path.join(HERE, 'check_kill_switch.py')
AISP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md')
MAIN = os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway', 'main.tf')
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


# Rollback, on invented versions of the cloud detection model.
models, reg = rollback.load()
models = copy.deepcopy(models)
v = lambda n, env=('cloud',): {'version': str(n), 'artifact': f'models/cloud-detection@sha256:{n:064d}', 'environments': list(env),
                               'serving_config': {'kind': 'kserve', 'path': f'serving/v{n}.yaml'}, 'certification': f'CERT-2099-00{n}', 'registered': '2099-01-0' + str(n)}
models['cloud-detection']['versions'] = [v(1), v(2), v(3, ('edge',)), v(4)]
good = [{'version': '1', 'certified': True}, {'version': '2', 'certified': True}, {'version': '4', 'certified': True}]
r, why = rollback.plan('cloud-detection', '4', 'blue', '2', good, models, reg)
expect('the target is the newest older certified cloud version', r and r['to'] == '2' and why is None)
expect('all traffic moves to the warm side', r and r['patch']['spec']['http'][0]['route'][0] == {'destination': {'host': 'cloud-detection-green-predictor'}, 'weight': 100})
expect('the whole serving configuration comes back', r and r['serving_config']['path'] == 'serving/v2.yaml')
expect('a mission-essential model gets ten minutes', r and r['recovery_minutes'] == 10)
withdrawn = [g for g in good if g['version'] != '2']
r, why = rollback.plan('cloud-detection', '4', 'blue', '2', withdrawn, models, reg)
expect('a withdrawn target is refused', r is None and 'withdrawn' in why)
r, why = rollback.plan('cloud-detection', '4', 'blue', '1', good, models, reg)
expect('a warm side holding another version is refused', r is None and 'release' in why)
r, why = rollback.plan('cloud-detection', '1', 'green', '0', good, models, reg)
expect('a first version has nothing to roll back to', r is None and 'no certified cloud version' in why)
r, why = rollback.plan('foundation', '2024-11-20', 'blue', '2024-08-06', good, models, reg)
expect('a vendor-hosted model is refused and pointed to its kill switch', r is None and 'kill switch' in why)

# Kill switches and containment.
tmp = tempfile.mkdtemp()
try:
    snap = os.path.join(tmp, 'snapshot.json')
    open(snap, 'w').write('{}')
    req, why = kill_switch.request('kill-ai-detection-inference', 'on', 'Notional fault', '00000000-0000-0000-0000-000000000006')
    expect('an API switch builds a PUT on its named value', req and req['method'] == 'PUT' and req['url'].endswith('/namedValues/kill-ai-detection-inference?api-version=2024-05-01') and req['body']['properties']['value'] == 'on')
    expect('the request goes to the Azure Government endpoint', req and req['url'].startswith('https://management.usgovcloudapi.net/'))
    for name, args in {'an unknown switch': ('kill-stranger', 'on'), 'a value a switch does not take': ('kill-ai-embedding', 'paused'),
                       'a level that does not exist': ('contain-coding-agent', 'quarantined')}.items():
        try:
            kill_switch.request(*args, 'Notional', 'sub')
            expect(f'{name} is refused', False)
        except ValueError:
            expect(f'{name} is refused', True)
    try:
        kill_switch.request('kill-ai-embedding', 'on', '  ', 'sub')
        expect('a flip with no reason is refused', False)
    except ValueError:
        expect('a flip with no reason is refused', True)
    req, why = kill_switch.request('contain-planning-agent', 'suspended', 'Notional', 'sub')
    expect('suspending an agent without its snapshot is refused', req is None and 'snapshot' in why)
    req, why = kill_switch.request('kill-coding-agent', 'on', 'Notional', 'sub')
    expect("switching off an agent's use case without its snapshot is refused", req is None)
    req, why = kill_switch.request('contain-planning-agent', 'suspended', 'Notional', 'sub', snap)
    expect('suspending an agent with its snapshot is built', req is not None)
    req, why = kill_switch.request('contain-planning-agent', 'read-only', 'Notional', 'sub')
    expect('holding an agent to drafting needs no snapshot', req is not None)

    # Snapshots.
    export = os.path.join(tmp, 'export.jsonl')
    rows = [{'time': '2099-01-05T10:00:00Z', 'app': 'mission-planning-agent', 'class': 'agent', 'action': 'tool-call', 'agent_session': 's-9',
             'delegation': ['planner@kestrel.mil', 'planning-agent'], 'tool': 'route-draft', 'policy_decision': 'deny', 'disposition': 'blocked'},
            {'time': '2099-01-05T10:05:00Z', 'app': 'mission-planning-agent', 'class': 'agent', 'action': 'session-end', 'agent_session': 's-9',
             'delegation': ['planner@kestrel.mil', 'planning-agent'], 'termination_reason': 'killed by policy'}]
    open(export, 'w', newline='\n').write(''.join(json.dumps(r) + '\n' for r in rows))
    m = agent_snapshot.manifest(export, 's-9')
    expect('the snapshot counts the records and the denials', m['records'] == 2 and m['denied'] == 1 and m['ended'] == 'killed by policy')
    expect('the snapshot hashes the export', len(m['sha256']) == 64)
    open(export, 'a', newline='\n').write(json.dumps(dict(rows[0], agent_session='s-10')) + '\n')
    try:
        agent_snapshot.manifest(export, 's-9')
        expect('an export mixing sessions is refused', False)
    except ValueError:
        expect('an export mixing sessions is refused', True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

CASES = {
    'a cold standby': ('reg', '  warm_replicas: 1\n', '  warm_replicas: 0\n'),
    'a rollback run by anyone': ('reg', '  operator: KESTREL ML Cluster Administrators\n', '  operator: KESTREL Developers\n'),
    'a criticality with no recovery time': ('reg', '    mission-essential: 10\n', ''),
    'a rollback of weights alone': ('reg', '  restores: [artifact, serving_config]\n', '  restores: [artifact]\n'),
    'a withdrawn version allowed back': ('reg', ', still kestrel.certified in the registry]', ']'),
    'an API with no switch': ('reg', '    ai-embedding:\n      owner: ML\n', '    ai-embeddings:\n      owner: ML\n'),
    'a use case switch held by another team': ('reg', '    planning-agent: { owner: Mission Team 2 }\n', '    planning-agent: { owner: Security }\n'),
    'a switch for a principal the gateway lacks': ('reg', '    detection-ingest: { owner: ML }\n', '    detection-ingest: { owner: ML }\n    stranger: { owner: ML }\n'),
    'a safe mode with no fallback': ('reg', '      fallback: Report search answers from the report index\'s keyword search, without the assistant\n', ''),
    'an automatic trip with no hold': ('reg', '    hold_seconds: 300\n', ''),
    'a trigger naming no activity': ('reg', 'monitor: AI-9.5.1 }', 'monitor: AI-9.99.1 }'),
    'a non-agent contained': ('reg', '  agents: [planning-agent, coding-agent]\n', '  agents: [planning-agent, coding-agent, alert-triage]\n'),
    'levels out of order': ('reg', "    - { level: read-only, gateway: Refuse any call that offers the model tools or functions, so the agent can draft text but cannot act }\n    - { level: suspended, gateway: Refuse every call with status 403 }\n",
                            "    - { level: suspended, gateway: Refuse every call with status 403 }\n    - { level: read-only, gateway: Refuse any call that offers the model tools or functions, so the agent can draft text but cannot act }\n"),
    'termination with no identity suspension': ('reg', '  terminate: [agent-sessions-end, PB-AR-07]\n', '  terminate: [agent-sessions-end]\n'),
    'a signal with no detection': ('reg', 'detection: AI agent session flooding its approvers }', 'detection: AI agent approvals }'),
    'no snapshot before termination': ('reg', '    before: [suspended, terminate]\n', '    before: [suspended]\n'),
    'a switch the apply resets': ('main', '''  value               = "off"

  lifecycle {
    ignore_changes = [value]''', '''  value               = "off"

  lifecycle {'''),
    'an AISP with no containment paragraph': ('aisp', '**Agent containment.** *Traces to AI-8.14.3.*', '**Agent containment.**'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {'reg': os.path.join(tmp, 'kill-switch.yaml'), 'aisp': os.path.join(tmp, 'aisp.md'), 'main': os.path.join(tmp, 'main.tf')}
    srcs = {'reg': os.path.join(HERE, 'kill-switch.yaml'), 'aisp': AISP, 'main': MAIN}

    def run():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['aisp'], paths['main']], capture_output=True, text=True)

    for k in paths:
        shutil.copyfile(srcs[k], paths[k])
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        for k in paths:
            shutil.copyfile(srcs[k], paths[k])
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'the rollback, switch, and snapshot tools behaved as their rules say, and {len(CASES)} broken copies rejected')
