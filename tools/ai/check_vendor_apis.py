"""Check the vendor model API register. AI-8.3.1 and AI-8.3.2, under AISP Section 2.

The rules:
  (1) Every permitted or prohibited row is a CCSD Section 2 row, no row is both, and raw
      collection, credentials, and key material are always prohibited.
  (2) Every use case a row names is current and runs on a vendor model the API serves, and
      every current use case on such a model sends at least one permitted row.
  (3) Every permitted row has a retention entry in the DMP's schedule.
  (4) The terms keep content in the IL5 regions, retained by nobody and trained on by
      nobody, with the provider's retention item confirmed and reconfirmed each year, and
      the AISP's table states the same terms. Retrieved context is counted as sent.
  (5) Every catalog model the API serves is an approved vendor model.
  (6) No API key exists: key access is denied in the non-person credential register and by
      the named Azure Policy definition and the plan rule, and no vault secret holds one.

Run from the repository root: python tools/ai/check_vendor_apis.py
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read()


def load_all():
    y = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
    return {'reg': y('tools', 'ai', 'vendor-apis.yaml'), 'inv': y('tools', 'ai', 'use-cases.yaml'),
            'catalog': y('tools', 'ai', 'catalog.yaml'), 'providers': y('tools', 'inherited', 'providers.yaml'),
            'npe': y('infra', 'identity', 'npe-governance.yaml'), 'secrets': y('infra', 'identity', 'secrets.yaml'),
            'ccsd': read('docs', '02-ccsd.md'), 'dmp': read('tools', 'github', 'wiki', 'Data-Management-Plan.md'),
            'aisp': read('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'),
            'rego': read('infra', 'policy', 'opa', 'secure_config.rego'),
            'policies': set(os.listdir(os.path.join(ROOT, 'infra', 'policy', 'azure', 'definitions')))}


def check(d):
    errors = []
    ccsd_rows = {int(m) for m in re.findall(r'^\| (\d+) \| ', d['ccsd'].split('## 3', 1)[0], re.M)}
    dmp_rows = {int(m) for m in re.findall(r'^\| (\d+) \| ', d['dmp'].split('<!-- retention:start -->', 1)[1], re.M)}
    current = {u['id']: u for u in d['inv']['use_cases'] if u.get('status') != 'retired'}
    approved = {e['id'] for e in d['catalog']['entries'] if e.get('category') == 'model' and e.get('status') == 'approved'}
    providers = {p['id']: p for p in d['providers'].get('open_items') or []}
    sec2 = d['aisp'].split('## 2.', 1)[1].split('\n## ', 1)[0]
    for api in d['reg']['apis']:
        a = api['id']
        perm = {p['row'] for p in api.get('permitted') or []}
        proh = set(api.get('prohibited') or [])
        # (1)
        for r in sorted(perm | proh):
            if r not in ccsd_rows:
                errors.append(f'(1) {a}: row {r} is not a CCSD Section 2 row')
        if perm & proh:
            errors.append(f'(1) {a}: rows {sorted(perm & proh)} are both permitted and prohibited')
        if not {1, 12, 13} <= proh:
            errors.append(f'(1) {a}: raw collection, credentials, and key material (rows 1, 12, 13) are always prohibited')
        # (2)
        models = {m for cid in api['catalog_ids'] for e in d['catalog']['entries'] if e['id'] == cid for m in e.get('used_by') or []}
        senders = set()
        for p in api.get('permitted') or []:
            if not p.get('what') or not p.get('use_cases'):
                errors.append(f"(2) {a}: row {p['row']} names no content or use case")
            for uc in p.get('use_cases') or []:
                u = current.get(uc)
                if not u or not set(u.get('models') or []) & models:
                    errors.append(f"(2) {a}: row {p['row']} names {uc}, which is not a current use case on this API")
                senders.add(uc)
        for uc, u in current.items():
            if set(u.get('models') or []) & models and uc not in senders:
                errors.append(f'(2) {a}: {uc} runs on this API but no permitted row says what it sends')
        # (3)
        for r in sorted(perm - dmp_rows):
            errors.append(f"(3) {a}: row {r} has no entry in the DMP's retention schedule")
        # (4)
        t = api.get('terms') or {}
        if not api.get('includes_retrieved_context'):
            errors.append(f'(4) {a}: retrieved context must count as content sent')
        if set(t.get('regions') or []) - {'usgovvirginia', 'usgovarizona'} or not t.get('regions'):
            errors.append(f'(4) {a}: content stays in the US Gov regions')
        if not str(t.get('retention', '')).startswith('None') or not str(t.get('training_use', '')).startswith('None'):
            errors.append(f'(4) {a}: the provider retains nothing and trains on nothing')
        item = providers.get(t.get('retention_provider_item'))
        if not item or item.get('status') != 'confirmed':
            errors.append(f"(4) {a}: provider item {t.get('retention_provider_item')} is not confirmed")
        if t.get('confirm_cadence') != 'Periodic (Annual)' or t.get('confirmed_by') != 'ISSM':
            errors.append(f'(4) {a}: the ISSM reconfirms the terms each year')
        for need in ('| What may be sent |', '| Residency |', '| Retention |', '| Training use |', '| Deletion |', '| Keys and access |'):
            if need not in sec2:
                errors.append(f"(4) the AISP's API table must state {need.strip('| ')}")
        # (5)
        for cid in api['catalog_ids']:
            if cid not in approved:
                errors.append(f'(5) {a}: {cid} is not an approved catalog model')
        # (6)
        c = api.get('credentials') or {}
        if c.get('api_keys') != 'none' or c.get('local_auth') != 'disabled':
            errors.append(f'(6) {a}: key access must be disabled, so no API key exists')
        npe = next((s for s in d['npe'].get('static_credentials') or [] if s.get('credential') == c.get('npe_entry')), None)
        if not npe or npe.get('status') not in ('denied', 'eliminated') or npe.get('policy') != c.get('denied_by'):
            errors.append(f'(6) {a}: the non-person credential register must deny the key under {c.get("denied_by")}')
        if f"{c.get('denied_by')}.json" not in d['policies']:
            errors.append(f"(6) {a}: no Azure Policy definition named {c.get('denied_by')}")
        if 'azurerm_cognitive_account' not in d['rego'] or 'local_auth_enabled != false' not in d['rego']:
            errors.append(f'(6) {a}: the plan rule must deny key authentication on the account')
        for s in d['secrets'].get('secrets') or []:
            if re.search(r'openai|aoai|cognitive', s.get('name', ''), re.I):
                errors.append(f"(6) {a}: vault secret {s['name']} looks like a model API key, which must not exist")
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Vendor model API check failed:', *errs, sep='\n  ')
        sys.exit(1)
    r = load_all()['reg']
    print(f"{len(r['apis'])} vendor model API with permitted content by CCSD row, IL5 residency, no retention, and no API key")
