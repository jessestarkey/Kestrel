"""Check KESTREL's deception register. DE-1.5.1 to DE-1.5.3.

The rules:
  (1) Every honeytoken and decoy has a unique ID and a known kind, and names a detection in
      infra/splunk/detections/deception.yaml whose search carries its reference or address.
      Every such detection is critical, so a trigger reaches the on-call analyst at once.
  (2) Every spoke has exactly one canary vault secret, and no canary shares a name with a
      secret the secrets register holds.
  (3) The canary directory accounts are exactly the ones the Ansible role creates, with the
      same paths and service principal names, and none is a real account in the non-person
      entity inventory.
  (4) Every data center segment holds a host decoy whose address sits inside its range, or
      records why it holds none. Every data lake zone holds a decoy dataset whose bucket no
      bucket policy or catalog store names.
  (5) No system that must never touch a decoy names one. No file under a kept_out path
      carries a canary reference, a decoy bucket, or a decoy address.
  (6) The register holds no value. No entry has a field named like a value, and no string
      in it is shaped like a credential. Each token's generation rule exists and fits its kind.
  (7) A decoy document names a decoy host and a canary that exist.
  (8) A decoy cannot be a foothold: the hub rule base denies the decoy address group as a
      source before its first allow rule, and Assets carries the Deception asset type.
  (9) A trigger is declared as confirmed: the severity model carries the deception event's
      floor and never lowers it for confidence.

Run from the repository root: python infra/deception/check.py [deception.yaml]
"""
import glob, ipaddress, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
KINDS = {'vault-secret', 'directory-account', 'document', 'host', 'dataset'}
GENERATION_FOR = {'vault-secret': 'vault-random', 'directory-account': 'ansible-discarded', 'document': 'none'}
VALUE_FIELDS = re.compile(r'(?i)^(value|password|secret|token|key|credential|pin|passphrase)$')
# A run of 20 or more characters with no space that mixes letters and digits, or upper and
# lower case, reads as a generated credential rather than a name.
SHAPED = re.compile(r'[A-Za-z0-9+/=_\-]{20,}')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def looks_like_value(s):
    for run in SHAPED.findall(s):
        mixed = sum(bool(re.search(c, run)) for c in (r'[a-z]', r'[A-Z]', r'[0-9]'))
        if mixed >= 2 and not re.fullmatch(r'[a-z0-9]+(?:[-_./:][a-z0-9]+)*', run.lower()) or mixed == 3:
            return True
    return False


def strings(node, path=''):
    """Every (field path, key, string) in a YAML tree."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield f'{path}.{k}', str(k), None
            yield from strings(v, f'{path}.{k}')
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f'{path}[{i}]')
    elif isinstance(node, str):
        yield path, None, node


def check(path=None):
    path = path or os.path.join(HERE, 'deception.yaml')
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    errors = []
    tokens, decoys = reg.get('honeytokens') or [], reg.get('decoys') or []
    entries = tokens + decoys
    dets = {d['name']: d for d in load('infra', 'splunk', 'detections', 'deception.yaml')['detections']}

    # (1)
    ids = [e.get('id') for e in entries]
    for e in entries:
        eid = e.get('id', '?')
        if ids.count(eid) > 1:
            errors.append(f'(1) {eid}: appears more than once')
        if e.get('kind') not in KINDS:
            errors.append(f"(1) {eid}: kind {e.get('kind')!r} is not one of {sorted(KINDS)}")
        d = dets.get(e.get('detection'))
        if not d:
            errors.append(f"(1) {eid}: names detection {e.get('detection')!r}, which deception.yaml does not hold")
            continue
        # A host matches on its address, a document on the address of the decoy serving it,
        # and every other entry on its reference.
        if e.get('kind') == 'host':
            want = e.get('address')
        elif e.get('kind') == 'document':
            want = next((x.get('address') for x in decoys if x.get('id') == e.get('decoy')), None)
        else:
            want = e.get('reference')
        if not want or want not in d['search']:
            errors.append(f"(1) {eid}: detection {d['name']!r} does not match {want}")
    for n, d in dets.items():
        if d.get('severity') != (reg.get('alerting') or {}).get('severity', 'critical'):
            errors.append(f'(1) {n}: a deception detection is {reg["alerting"]["severity"]}, not {d.get("severity")}')

    # (2)
    spokes = sorted(os.path.basename(p)[:-7] for p in glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', '*.tfvars'))
                    if not p.endswith('common.tfvars'))
    vault = [t for t in tokens if t.get('kind') == 'vault-secret']
    for s in spokes:
        n = sum(t.get('spoke') == s for t in vault)
        if n != 1:
            errors.append(f'(2) spoke {s}: holds {n} canary vault secrets, not one')
    for t in vault:
        if t.get('spoke') not in spokes:
            errors.append(f"(2) {t['id']}: names spoke {t.get('spoke')}, which the landing zone does not build")
    real = {s['name'] for s in load('infra', 'identity', 'secrets.yaml')['secrets']}
    for t in vault:
        if t.get('reference') in real:
            errors.append(f"(2) {t['id']}: {t['reference']} is a real secret's name in the secrets register")

    # (3)
    role = {a['sam']: a for a in load('infra', 'ansible', 'roles', 'deception_accounts', 'defaults', 'main.yml')['deception_accounts_entries']}
    accounts = {t['reference']: t for t in tokens if t.get('kind') == 'directory-account'}
    for sam in sorted(set(role) ^ set(accounts)):
        errors.append(f"(3) {sam}: is in {'the Ansible role' if sam in role else 'the register'} only")
    for sam in sorted(set(role) & set(accounts)):
        if role[sam]['path'] != accounts[sam].get('path') or role[sam].get('spn') != accounts[sam].get('spn'):
            errors.append(f'(3) {sam}: its path or service principal name differs between the register and the role')
    sa = load('infra', 'identity', 'workloads.yaml')['service_accounts']
    for sam in sorted(set(accounts) & {a['name'] for a in sa.get('accounts', []) + sa.get('application_accounts', [])}):
        errors.append(f'(3) {sam}: is a real account in the non-person entity inventory')

    # (4)
    segs = {s['id']: s for s in load('infra', 'network', 'segments.yaml')['segments']}
    skipped = {x['segment'] for x in reg.get('segments_without_decoy') or [] if x.get('reason')}
    hosts = [d for d in decoys if d.get('kind') == 'host']
    for sid, s in segs.items():
        if s['site'] == 'data_center' and sid not in skipped and not any(d.get('segment') == sid for d in hosts):
            errors.append(f'(4) {sid}: a data center segment with no decoy and no recorded reason')
    addrs = [d.get('address') for d in hosts]
    for d in hosts:
        s = segs.get(d.get('segment'))
        try:
            inside = s and ipaddress.ip_address(d['address']) in ipaddress.ip_network(s['range'])
        except (KeyError, ValueError):
            inside = False
        if not inside:
            errors.append(f"(4) {d['id']}: address {d.get('address')} is not inside segment {d.get('segment')}")
        if addrs.count(d.get('address')) > 1:
            errors.append(f"(4) {d['id']}: shares its address with another decoy")
    datasets = [d for d in decoys if d.get('kind') == 'dataset']
    for sid, s in segs.items():
        if 'data lake zone' in s['holds'] and not any(d.get('segment') == sid for d in datasets):
            errors.append(f'(4) {sid}: a data lake zone with no decoy dataset')
    buckets = {z['bucket'] for z in load('infra', 'storage', 'baselines.yaml')['on_premises_storage']['zones']}
    buckets |= {s['id'] for s in load('infra', 'catalog', 'stores.yaml')['stores']}
    for d in datasets:
        if d.get('reference') in buckets:
            errors.append(f"(4) {d['id']}: {d['reference']} is a real store's bucket")

    # (5)
    marks = {t['reference'] for t in tokens if t.get('kind') in ('vault-secret', 'directory-account')} | {d['reference'] for d in datasets} | set(addrs)
    for k in reg.get('kept_out') or []:
        for p in k.get('paths') or []:
            for top, _, files in os.walk(os.path.join(ROOT, p)):
                for f in files:
                    if f.endswith(('.pyc', '.png', '.ckl', '.cklb')):
                        continue
                    try:
                        text = open(os.path.join(top, f), encoding='utf-8').read()
                    except UnicodeDecodeError:
                        continue
                    for m in sorted(marks):
                        if re.search(r'(?<![\w.-])' + re.escape(m) + r'(?![\w-])', text):
                            rel = os.path.relpath(os.path.join(top, f), ROOT).replace(os.sep, '/')
                            errors.append(f"(5) {rel}: names {m}, which {k['what']} must never touch")

    # (6)
    for where, key, s in strings(reg):
        if key is not None and VALUE_FIELDS.match(key):
            errors.append(f'(6) {where}: a field named like a value. The register holds references only')
        elif s is not None and looks_like_value(s):
            errors.append(f'(6) {where}: a string shaped like a credential. The register holds references only')
    rules = reg.get('generation') or {}
    for t in tokens:
        g = t.get('generation')
        if g not in rules:
            errors.append(f"(6) {t['id']}: generation {g!r} is not a rule the register defines")
        elif t.get('kind') in GENERATION_FOR and g != GENERATION_FOR[t['kind']]:
            errors.append(f"(6) {t['id']}: a {t['kind']} is generated by {GENERATION_FOR[t['kind']]}, not {g}")

    # (7)
    canaries = {t['id'] for t in tokens if t.get('kind') in ('vault-secret', 'directory-account')}
    for t in tokens:
        if t.get('kind') == 'document':
            if t.get('decoy') not in {d['id'] for d in hosts} or t.get('names') not in canaries:
                errors.append(f"(7) {t['id']}: names decoy {t.get('decoy')} and canary {t.get('names')}, which must both exist")

    # (8)
    rb = load('infra', 'network', 'rulebase.yaml')
    group = (reg.get('platform') or {}).get('firewall_group')
    rule_list = rb['rules']
    deny = next((i for i, r in enumerate(rule_list) if r['action'] == 'deny' and r['source'] == [group] and r['destination'] == ['any']), None)
    first_allow = next((i for i, r in enumerate(rule_list) if r['action'] == 'allow'), len(rule_list))
    if group not in (rb.get('dynamic_groups') or {}) or deny is None or deny > first_allow:
        errors.append(f'(8) the rule base must deny {group} as a source before its first allow rule')
    if 'Deception asset' not in load('infra', 'inventory', 'assets-schema.yaml')['object_types']:
        errors.append('(8) Assets carries no Deception asset type, so scanners cannot exclude decoys')

    # (9)
    sev = load('infra', 'response', 'severity.yaml')
    ev = (reg.get('alerting') or {}).get('severity_event')
    if ev not in sev['inputs']['event'] or ev not in (sev.get('confirmed_events') or []):
        errors.append(f'(9) the severity model must carry {ev} as an event floor that confidence never lowers')
    return errors


if __name__ == '__main__':
    errs = check(sys.argv[1] if len(sys.argv) > 1 else None)
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'deception.yaml'), encoding='utf-8'))
    print(f"Deception: {len(reg['honeytokens'])} honeytokens and {len(reg['decoys'])} decoys, each matched by a critical detection, "
          'with no value in the register and none named by a system kept out of them')
