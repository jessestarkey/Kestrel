"""Prove the collection check rejects a broken register or playbook, and the planner sends
each target to the right collector. RS-2.3.1.

Each case edits a copy of the inputs in memory and runs check_collection.check on it.
Run from the repository root: python infra/response/test_collection.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_collection as cc
import collect

y = cc.y
BASE = {
    'reg': y('infra', 'response', 'collection.yaml'),
    'coverage': y('infra', 'endpoint', 'coverage.yaml'),
    'endpoint': y('infra', 'endpoint', 'response.yaml'),
    'forensics': y('infra', 'response', 'forensics.yaml'),
    'store': y('infra', 'response', 'evidence-store.yaml'),
    'playbooks': y('infra', 'splunk', 'playbooks.yaml'),
    'irp': open(os.path.join(cc.ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read(),
}


def cls(d, name):
    return next(c for c in d['reg']['classes'] if c['class'] == name)


def pb(d, pid):
    return next(p for p in d['playbooks']['playbooks'] if p['id'] == pid)


CASES = {
    'a coverage class with no entry': lambda d: d['reg']['classes'].remove(cls(d, 'KVM hosts')),
    'an entry that is no class': lambda d: d['reg']['classes'].append({'class': 'Printers', 'runs': 'playbook', 'steps': ['log-export']}),
    'steps out of volatility order': lambda d: cls(d, 'RHEL servers').update(steps=['volatile-state', 'memory-capture', 'log-export']),
    'an undefined step': lambda d: cls(d, 'RHEL servers').update(steps=['memory-capture', 'swap-capture']),
    'a capture kind the toolchain cannot read': lambda d: d['reg']['steps']['log-export'].update(kind='pcap'),
    'memory from a Tier 0 host': lambda d: cls(d, 'Tier 0 RHEL servers').update(steps=['memory-capture', 'volatile-state']),
    'a playbook reaching Tier 0': lambda d: cls(d, 'Tier 0 Windows servers and workstations').update(runs='playbook'),
    'HSMs not listed as never collected': lambda d: d['reg']['never'].pop(0),
    'a script outside the library': lambda d: d['reg']['steps']['volatile-state']['script'].update(rhel='collect.sh'),
    'memory with no tool for the system': lambda d: d['reg']['memory_tools'].pop('windows'),
    'isolation before collection': lambda d: pb(d, 'PB-HOST-ISOLATE').update(steps=['incident-enrich', 'host-isolate', 'evidence-collect']),
    'a fabric quarantine before collection': lambda d: pb(d, 'PB-DC-HOST-QUARANTINE').update(steps=['incident-enrich', 'aci-quarantine', 'evidence-collect']),
    'a collecting identity that can isolate': lambda d: d['playbooks']['identities']['defender-xdr-evidence']['permissions'].append('Machine.Isolate'),
    'collection through the isolation identity': lambda d: d['playbooks']['actions']['evidence-collect'].update(platform='defender-xdr'),
    'a writer that can read captures back': lambda d: d['reg']['writes'].update(principal='forensic-responders'),
    'an IRP that does not trace collection': lambda d: d.update(irp=d['irp'].replace('*Traces to RS-2.3.1.*', '')),
}

failed = []
if cc.check(**copy.deepcopy(BASE)):
    failed.append('the real registers')
for name, edit in CASES.items():
    d = copy.deepcopy(BASE)
    edit(d)
    bad = cc.check(**d)
    print(f"{'rejected' if bad else 'ACCEPTED'}: {name}")
    if not bad:
        failed.append(name)

# The planner, against the real registers.
reg, cont = BASE['reg'], y('infra', 'response', 'containment.yaml')
PLANS = [
    (('web01', 'RHEL servers', 'KESTREL Production'), 'collect', 'memory-capture'),
    (('vdi-01', 'VDI session hosts', 'KESTREL Production'), 'collect', 'memory-capture'),
    (('dc01', 'Tier 0 Windows servers and workstations', 'KESTREL Tier 0'), 'manual', 'volatile-state'),
    (('web02', 'RHEL servers', 'Ungrouped devices (default)'), 'manual', 'volatile-state'),
    (('spare-gcs-01', 'RHEL servers', 'KESTREL Production'), 'manual', 'log-export'),
    (('hsm-a', 'HSMs', ''), 'refuse', None),
    (('', 'RHEL servers', 'KESTREL Production'), 'refuse', None),
    (('box', 'Printers', 'KESTREL Production'), 'manual', None),
]
for args, want, first in PLANS:
    out = collect.decide(*args, reg, cont)
    got_first = (out.get('steps') or [{}])[0].get('step')
    memory = any(s['step'] == 'memory-capture' for s in out.get('steps') or [])
    ok = out['decision'] == want and (first is None or got_first == first)
    if out['decision'] == 'manual' and out.get('runs') == 'Tier 0 administrators' and memory:
        ok = False
    print(f"{'planned' if ok else 'WRONG'}: {args[0] or '(no name)'} as {want}")
    if not ok:
        failed.append(f'plan for {args}')
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken inputs rejected, and {len(PLANS)} targets planned to the right collector')
