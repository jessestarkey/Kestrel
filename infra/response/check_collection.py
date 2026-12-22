"""Check KESTREL's evidence collection at incident declaration. RS-2.3.1, under IRP Section 4.

The rules:
  (1) Classes. Every class of the endpoint coverage baseline has a collection entry, and
      every entry is a coverage class or one of the platform kinds the file names.
  (2) Order. Each class lists its steps in volatility order, every step exists, and each
      capture kind is one the forensic toolchain reads.
  (3) Key material. A Tier 0 class captures no memory and no playbook runs it, and every
      coverage exclusion that holds keys is never collected, with the datalink crypto
      modules.
  (4) Tools. Each script a step names is in the live response library for its system,
      and each system a playbook captures memory on names its memory tool.
  (5) Before containment. In every playbook, each containment step in before comes after
      a collecting step.
  (6) Identity and store. The collecting identity can collect and cannot isolate, and the
      principal that writes captures can only add them.
  (7) The IRP's Section 4 says collection runs before containment, tracing to RS-2.3.1.

Run from the repository root: python infra/response/check_collection.py [collection.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLATFORM_KINDS = {'Azure platform resources', 'Fleet and ground segment equipment'}
KEY_EXCLUSIONS = {'HSMs', 'Backup key manager'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def check(reg, coverage, endpoint, forensics, store, playbooks, irp):
    errors = []
    steps = reg.get('steps') or {}
    classes = {c.get('class'): c for c in reg.get('classes') or []}
    cov = {c['name'] for c in coverage['classes']}
    # (1) Classes.
    for n in sorted(cov - set(classes)):
        errors.append(f'{n}: a coverage class with no collection entry')
    for n in sorted(set(classes) - cov - PLATFORM_KINDS):
        errors.append(f'{n}: neither a coverage class nor a platform kind')
    # (2) Order.
    reads = {k for t in forensics['tools'] for k in t.get('reads') or []}
    for n, c in classes.items():
        names = c.get('steps') or []
        if not names:
            errors.append(f'{n}: collects nothing')
        missing = [s for s in names if s not in steps]
        if missing:
            errors.append(f'{n}: steps {missing} are not defined')
            continue
        orders = [steps[s]['order'] for s in names]
        if orders != sorted(orders) or len(set(orders)) != len(orders):
            errors.append(f'{n}: steps must run in volatility order, most volatile first')
    for s, st in steps.items():
        if st.get('kind', s) not in reads:
            errors.append(f"step {s}: capture kind {st.get('kind', s)} is not one the forensic toolchain reads")
    # (3) Key material.
    for n, c in classes.items():
        if n.startswith('Tier 0') and ('memory-capture' in (c.get('steps') or []) or c.get('runs') == 'playbook'):
            errors.append(f'{n}: a Tier 0 class captures no memory and no playbook runs it')
    never = {str(x.get('what')) for x in reg.get('never') or []}
    excluded = {e['name'] for e in coverage.get('excluded') or []}
    for n in sorted((KEY_EXCLUSIONS & excluded) - never) + sorted({'Datalink crypto modules'} - never):
        errors.append(f'{n}: holds key material, so it must be listed as never collected')
    # (4) Tools.
    lib = {(s['name'], s['os']) for s in endpoint.get('library') or []}
    for s, st in steps.items():
        for os_, script in (st.get('script') or {}).items():
            if (script, os_) not in lib:
                errors.append(f'step {s}: script {script} is not in the live response library for {os_}')
    for n, c in classes.items():
        if c.get('runs') == 'playbook' and 'memory-capture' in (c.get('steps') or []):
            if not c.get('os') or c['os'] not in (reg.get('memory_tools') or {}):
                errors.append(f'{n}: captures memory, so its system needs a memory tool')
        if c.get('runs') == 'playbook' and 'volatile-state' in (c.get('steps') or []) and c.get('os') not in (steps.get('volatile-state', {}).get('script') or {}):
            errors.append(f'{n}: records volatile state, so its system needs a script')
    # (5) Before containment.
    collect = set(reg.get('collect_actions') or [])
    for p in playbooks.get('playbooks') or []:
        seen = False
        for s in p.get('steps') or []:
            if s in collect:
                seen = True
            elif s in (reg.get('before') or []) and not seen:
                errors.append(f"{p['id']}: runs {s} before any evidence is collected")
    for a in collect:
        if a not in (playbooks.get('actions') or {}):
            errors.append(f'{a}: a collecting action that is not in the playbook catalog')
    # (6) Identity and store.
    plat = (playbooks.get('actions') or {}).get('evidence-collect', {}).get('platform')
    ident = (playbooks.get('identities') or {}).get(plat) or {}
    perms = set(ident.get('permissions') or [])
    if not {'Machine.CollectForensics', 'Machine.LiveResponse'} <= perms or 'Machine.Isolate' in perms:
        errors.append('evidence-collect: its identity collects forensics and runs live response, and cannot isolate')
    if plat == 'defender-xdr':
        errors.append('evidence-collect: uses its own identity, so the isolation identity never gains live response')
    principal = (reg.get('writes') or {}).get('principal')
    grants = [g for g in store['store']['grants'] if g['principal'] == principal]
    if not grants or any(set(g['actions']) != {'s3:PutObject'} for g in grants):
        errors.append(f'writes: {principal} must exist in the evidence store and only add objects')
    # (7) The IRP.
    sec4 = re.search(r'^## 4\. .*?(?=^## |\Z)', irp, re.S | re.M)
    sec4 = sec4.group(0) if sec4 else ''
    if '**Collection.** *Traces to RS-2.3.1.*' not in sec4 or 'before any containment' not in sec4:
        errors.append('IRP Section 4 must say collection runs before any containment, tracing to RS-2.3.1')
    return errors


if __name__ == '__main__':
    reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'collection.yaml'), encoding='utf-8'))
    pb = y('infra', 'splunk', 'playbooks.yaml')
    errors = check(reg, y('infra', 'endpoint', 'coverage.yaml'), y('infra', 'endpoint', 'response.yaml'),
                   y('infra', 'response', 'forensics.yaml'), y('infra', 'response', 'evidence-store.yaml'), pb,
                   open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read())
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    auto = sum(c['runs'] == 'playbook' for c in reg['classes'])
    print(f"Evidence collection: {len(reg['classes'])} classes in volatility order, {auto} by playbook, "
          f"{len(reg['never'])} never collected, and every containment playbook collects first")
