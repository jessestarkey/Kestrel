"""Prove ot_validation.py builds the matrix from the model and catches a leaking boundary.

Run from the repository root: python infra/network/test_ot_validation.py
"""
import csv, io, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ot_validation as v

model = yaml.safe_load(open(os.path.join(HERE, 'ot-zones.yaml'), encoding='utf-8'))
rows = v.matrix(model)
exp = {(r['site'], r['from'], r['to'], r['application']): r['expected'] for r in rows}
fails = []


def check(name, cond):
    print(f"{'ok' if cond else 'FAILED'}: {name}")
    if not cond:
        fails.append(name)


check('a station reaches the staging servers over SFTP', exp[('os1', 'stations', 'it-ot-dmz-staging', 'ssh')] == 'allow')
check('a station never reaches the data center beyond the DMZ', all(e == 'deny' for k, e in exp.items() if 'datacenter' in k[1:3]))
check('the command uplink stays between the station and its datalink', exp[('os1', 'stations', 'aircraft-datalinks', 'kestrel-uas-command')] == 'allow'
      and all(e == 'deny' for k, e in exp.items() if k[3] == 'kestrel-uas-command' and k[1:3] != ('stations', 'aircraft-datalinks')))
check('the reserved workstation is reached by nothing', all(e == 'deny' for k, e in exp.items() if 'payload-workstation' in k[1:3]))
check('the canary application is denied everywhere', all(e == 'deny' for k, e in exp.items() if k[3] == v.CANARY))
check('the jump hosts reach a station but not the reverse over RDP', exp[('os2', 'it-ot-dmz-jump', 'stations', 'ms-rdp')] == 'allow'
      and exp[('os2', 'stations', 'it-ot-dmz-jump', 'ms-rdp')] == 'deny')

results = [{**{k: r[k] for k in ('site', 'from', 'to', 'application')}, 'result': r['expected']} for r in rows]
check('results that match the model pass', v.compare(rows, results) == [])
leak = [dict(r) for r in results]
i = next(n for n, r in enumerate(leak) if r['from'] == 'launch-recovery' and r['to'] == 'it-ot-dmz-relays' and r['application'] == 'ssl')
leak[i]['result'] = 'allow'
p = v.compare(rows, leak)
check('a leaking boundary is reported', len(p) == 1 and 'boundary did not hold' in p[0])
blocked = [dict(r) for r in results]
j = next(n for n, r in enumerate(blocked) if r['result'] == 'allow')
blocked[j]['result'] = 'deny'
check('a blocked conduit is reported', any('authorized conduit is blocked' in x for x in v.compare(rows, blocked)))
check('an untested case is reported', any('was not tested' in x for x in v.compare(rows, results[1:])))
model['conduits'][3]['active'] = True
check('activating the reserved conduit opens it in the matrix', any(r['expected'] == 'allow' and r['to'] == 'payload-workstation' for r in v.matrix(model)))

if fails:
    sys.exit(f'{len(fails)} failed')
print(f'{len(rows)} cases built and compared correctly')
