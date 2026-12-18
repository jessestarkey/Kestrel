"""Check KESTREL's confidential-computing evaluation. DA-2.4.2.

The rules, from KMP Section 2:
  (1) Every component the system description places in the ML and mission team spokes is
      a candidate or a store at rest, once, and nothing else is.
  (2) Every candidate names the CCSD rows it processes. One not required cites at least
      one ground this file defines, and one required names its confidential size.
  (3) The triggers are listed, and the requirements name the sizes, attestation before
      any key is released, secure key release, and a performance measurement.
  (4) Every store at rest says what covers it, and every out-of-scope place says why.
  (5) KMP Section 2 points to this file.

Run from the repository root: python infra/crypto/check_confidential.py [confidential-computing.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'confidential-computing.yaml'), encoding='utf-8'))
desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
kmp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md'), encoding='utf-8').read()
SPOKES = ('ML Dev/Test', 'ML Prod', 'Mission Team 1 Prod', 'Mission Team 2 Prod')
errors = []

# (1) Coverage.
want = {m.group(1) for m in re.finditer(r'^\| ([^|]+?) \| ([^|]+?) \| [^|]+ \| Cloud \|', desc, re.M)
        if any(s in m.group(2) for s in SPOKES)}
names = [c['component'] for c in reg['candidates']] + [s['component'] for s in reg['at_rest']]
if len(names) != len(set(names)):
    errors.append('a component is listed twice')
for n in sorted(want - set(names)):
    errors.append(f'{n}: a workload in the ML or mission team spokes with no evaluation')
for n in sorted(set(names) - want):
    errors.append(f'{n}: not a cloud component of the ML or mission team spokes')

# (2) Each candidate.
for c in reg['candidates']:
    n = c['component']
    if not c.get('rows') or not all(isinstance(r, int) and 1 <= r <= 18 for r in c['rows']):
        errors.append(f'{n}: name the CCSD rows it processes')
    if c.get('required') is True:
        if not c.get('size'):
            errors.append(f'{n}: a required deployment names its confidential size')
    elif c.get('required') is False:
        bad = set(c.get('grounds') or []) - set(reg['grounds'])
        if not c.get('grounds') or bad:
            errors.append(f"{n}: cite the grounds that make it unnecessary, from {sorted(reg['grounds'])}")
    else:
        errors.append(f'{n}: say whether it is required')

# (3) Triggers and requirements.
if not reg.get('triggers'):
    errors.append('list what reopens the evaluation')
req = reg.get('requirements') or {}
for f in ('sizes', 'attestation', 'key_release', 'performance'):
    if not req.get(f):
        errors.append(f'the requirements must name {f}')
if 'before' not in str(req.get('attestation', '')) or 'key' not in str(req.get('attestation', '')):
    errors.append('attestation must be verified before the workload receives any key')

# (4) The rest.
for s in reg['at_rest']:
    if not s.get('covered_by'):
        errors.append(f"{s['component']}: say what protects it at rest")
for o in reg.get('out_of_scope') or []:
    if not o.get('why'):
        errors.append(f"{o['where']}: say why confidential computing does not apply")

# (5) The plan.
sec2 = kmp[kmp.find('## 2.'):kmp.find('## 3.')]
if 'confidential-computing.yaml' not in sec2:
    errors.append('KMP Section 2 must point to infra/crypto/confidential-computing.yaml')

if errors:
    sys.exit('\n'.join(errors))
req_n = sum(1 for c in reg['candidates'] if c['required'])
print(f"{len(reg['candidates'])} workloads evaluated for confidential computing, {req_n} required, "
      f"{len(reg['at_rest'])} stores covered at rest, {len(reg['triggers'])} triggers to reopen")
