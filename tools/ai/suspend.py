"""Write the fast-track suspension worksheet for one catalog entry. AI-1.4.3, under AISP Section 2.

When the ML Team lead suspends an approved component, this names everything the removal
reaches before it is made final:
  - every model in the use case inventory that relies on the entry in the catalog
  - every current use case on those models, with the version it runs, its tier, and its
    sponsor, from impact.py
  - with --boms DIR, every model version whose AI-BOM in DIR names the component, from
    ai_bom.py, so a version already in the registry is found even if the catalog's
    used_by list missed it
  - the enforcement step for the entry's category, from the catalog's suspension block,
    and the deadlines for the ISSO's confirmation and the enforcement update

It changes nothing. The suspension itself is the catalog change that sets the entry's
status, which check_catalog.py then holds to the suspension block.

Run from the repository root:
    python tools/ai/suspend.py ENTRY --grounds TEXT [--boms DIR] [--out FILE]
"""
import argparse, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import impact  # noqa: E402


def worksheet(catalog, uses, entry_id, grounds, boms=None):
    e = next((x for x in catalog['entries'] if x['id'] == entry_id), None)
    if not e:
        raise ValueError(f'{entry_id} is not a catalog entry')
    s = catalog['suspension']
    if grounds not in s['grounds']:
        raise ValueError(f"{grounds} is not a ground for fast-track suspension: {', '.join(s['grounds'])}")
    models = sorted(set(e.get('used_by') or []))
    cases = {}
    for m in models:
        for row in impact.affected(uses, m):
            cases.setdefault(row['id'], dict(row, models=[]))['models'].append(f"{m} at {row['version']}")
    versions = []
    if boms:
        import ai_bom
        for ref in (e['name'], e['id']):
            versions += [v for v in ai_bom.affected(boms, ref) if v not in versions]
    lines = [f"# Fast-track suspension worksheet: {e['name']}", '',
             f"**Entry:** `{e['id']}`, {catalog['categories'][e['category']]['name'].lower()}. **Grounds:** {grounds}.", '',
             f"**Suspended by:** {s['suspended_by']}, at once. **Confirmed by:** {s['confirmed_by']}, within {s['confirm_hours']} hours.", '',
             '## Models that rely on it', '']
    lines += [f'- {m}: {uses["models"].get(m, m)}' for m in models] or ['- None']
    lines += ['', '## Use cases affected', '', '| Use case | Runs | Tier | Sponsor | Status |', '|---|---|---|---|---|']
    lines += [f"| {c['id']}: {c['name']} | {', '.join(c['models'])} | {c['tier']} | {c['sponsor']} | {c['status']} |" for c in cases.values()]
    lines += ['', '## Model versions whose AI-BOM names it', '']
    if boms is None:
        lines.append('Not checked. Run again with --boms over the registry\'s AI-BOMs before removal is final.')
    else:
        lines += [f'- {v}' for v in versions] or ['- None in the AI-BOMs given']
    lines += ['', '## Enforcement', '', f"{s['enforcement'][e['category']]}, within {s['enforcement_hours']} hours of the ISSO's confirmation.",
              '', 'A deployment not remediated within the VPMP\'s deadline for the triggering severity goes to Risk Acceptance Process (RK-1.4) with a remediation deadline.']
    return '\n'.join(lines) + '\n', models, list(cases), versions


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument('entry')
    p.add_argument('--grounds', required=True)
    p.add_argument('--boms')
    p.add_argument('--out')
    a = p.parse_args(argv)
    catalog = yaml.safe_load(open(os.path.join(HERE, 'catalog.yaml'), encoding='utf-8'))
    uses = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
    try:
        text, models, cases, versions = worksheet(catalog, uses, a.entry, a.grounds, a.boms)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2
    if a.out:
        open(a.out, 'w', encoding='utf-8', newline='\n').write(text)
    else:
        print(text)
    print(f'{a.entry}: {len(models)} models, {len(cases)} use cases, and {len(versions)} AI-BOM matches to remediate', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
