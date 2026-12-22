"""Write an incident's eradication worksheet from its established scope. RS-3.4.1 to
RS-3.4.3, under IRP Section 5 and infra/response/eradication.yaml.

The worksheet has three parts, one per part of the close gate:
  persistence  each affected system with the persistence classes its platform is hunted
               for, and whether the rebuild criteria already apply
  rotation     every credential the adversary could have reached, from the identity
               inventory and the secrets register, in the stage order that keeps
               consumers working, each with its mechanism and how it is verified
  closure      the entry vector, how every instance of it is found, and how closure is
               verified
It reads what the scope could reach, not what the adversary was seen using, so a secret
a compromised identity could read is rotated even if no read was logged.

Scope, as JSON:
  {"incident": "INC-YYYY-NNNN",
   "systems": [{"name": "...", "platform": "windows|rhel|aks|serverless|entra|azure|directory|model|ot",
                "rebuild_criteria": [<index into eradication.yaml rebuild.when>]}],
   "workload_identities": [...], "service_accounts": [...], "vaults": [<spoke>],
   "person_accounts": [...], "signing_keys": [...], "cmks": [...], "tier0": false,
   "vector": {"kind": "vulnerability|misconfiguration|exposed-service|vendor-product", "ref": "..."}}
Run: python infra/response/eradication.py scope.json
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SECRET_KIND = {'rotator': 'rotator', 'pipeline': 'pipeline', 'owner': 'owner', 'renewal': 'certificate'}
ACCOUNT_KIND = {'gmsa': 'gmsa', 'certificate': 'certificate', 'secret': 'cpm'}
SIGNING_KEYS = {'devtest-signing', 'release-signing'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load():
    return {'reg': y('infra', 'response', 'eradication.yaml'), 'inv': y('infra', 'identity', 'workloads.yaml'),
            'secrets': y('infra', 'identity', 'secrets.yaml')}


def worksheet(scope, data=None):
    data = data or load()
    reg, inv, sec = data['reg'], data['inv'], data['secrets']
    if not re.fullmatch(reg['incident_pattern'], str(scope.get('incident', ''))):
        return {'refused': [f"{scope.get('incident')!r} is not an incident record key"]}
    problems = []

    # Persistence, by platform.
    persistence = []
    for s in scope.get('systems') or []:
        plat = s.get('platform')
        if plat == 'ot':
            persistence.append({'system': s['name'], 'hunts': [], 'rebuild': reg['rebuild']['ot']})
            continue
        hunts = [p['id'] for p in reg['persistence'] if plat in p['platforms']]
        if not hunts:
            problems.append(f"{s['name']}: no persistence class covers platform {plat!r}, so it is rebuilt")
        crit = [reg['rebuild']['when'][i] for i in s.get('rebuild_criteria') or [] if 0 <= i < len(reg['rebuild']['when'])]
        persistence.append({'system': s['name'], 'hunts': hunts, 'rebuild': crit or (None if hunts else [reg['rebuild']['when'][2]])})

    # Rotation: what each item of scope could reach.
    items = {}

    def add(name, kind, why):
        items.setdefault((name, kind), set()).add(why)

    secrets = {s['name']: s for s in sec['secrets']}
    ids = {w['name']: w for w in inv['identities']}
    for w in scope.get('workload_identities') or []:
        if w not in ids:
            problems.append(f'{w}: not in the workload identity inventory')
            continue
        for g in ids[w].get('vault_grants') or []:
            if g['kind'] == 'key':
                add(g['name'], 'signing-key' if g['name'] in SIGNING_KEYS else 'cmk', f'{w} holds {g["role"]} on it')
            elif g['name'] in secrets:
                add(g['name'], SECRET_KIND[secrets[g['name']]['rotation']], f'{w} reads it')
    for v in scope.get('vaults') or []:
        for s in sec['secrets']:
            if s.get('vault') == v:
                add(s['name'], SECRET_KIND[s['rotation']], f'it is in the {v} vault')
    accts = {a['name']: a for a in inv['service_accounts']['accounts']}
    chosen = list(scope.get('service_accounts') or [])
    if scope.get('tier0'):
        chosen += [n for n, a in accts.items() if a.get('tier') == 'tier0']
        add('krbtgt', 'krbtgt', 'the incident reached Tier 0')
        for s in (sec.get('cyberark') or {}).get('secrets') or []:
            add(s['name'], SECRET_KIND[s['rotation']], 'the incident reached Tier 0')
    for n in chosen:
        if n not in accts:
            problems.append(f'{n}: not in the service account inventory')
            continue
        add(n, ACCOUNT_KIND[accts[n]['kind']], 'its account is in scope')
    for p in scope.get('person_accounts') or []:
        add(p, 'cac-binding', 'its account is in scope')
    for k in scope.get('signing_keys') or []:
        add(k, 'signing-key', 'the key is in scope')
    for k in scope.get('cmks') or []:
        add(k, 'cmk', 'the key is in scope')
    stage = {k: st['id'] for st in reg['rotation']['stages'] for k in st['kinds']}
    mech = reg['rotation']['mechanisms']
    rotation = sorted(({'credential': n, 'kind': k, 'stage': stage[k], 'how': mech[k]['how'], 'verify': mech[k]['verify'],
                        'why': sorted(w)} for (n, k), w in items.items()), key=lambda r: (r['stage'], r['credential']))

    # Closure.
    v = scope.get('vector') or {}
    vec = reg['closure']['vectors'].get(v.get('kind'))
    if not vec:
        problems.append(f"the entry vector {v.get('kind')!r} is not one the register knows, so closure cannot be planned")
    closure = {'vector': v, **(vec or {}), 'not_verification': reg['closure']['not_verification'], 'no_fix': reg['closure']['no_fix']}

    out = {'incident': scope['incident'], 'persistence': persistence, 'rotation': rotation, 'closure': closure,
           'native': reg['rotation']['native'] if scope.get('workload_identities') else None,
           'close_gate': reg['close_gate']}
    if problems:
        out['problems'] = problems
    return out


def may_close(record, reg=None):
    """An incident closes only when every part of the gate is recorded complete."""
    reg = reg or load()['reg']
    missing = [p for p, f in (('persistence', 'persistence_hunted'), ('rotation', 'rotation_verified'), ('closure', 'verified_by'))
               if p in reg['close_gate'] and not record.get(f)]
    return not missing, missing


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    res = worksheet(json.load(open(sys.argv[1], encoding='utf-8')))
    print(json.dumps(res, indent=2))
    sys.exit(1 if 'refused' in res else 0)
