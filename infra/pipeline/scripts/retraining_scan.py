"""Assess the retraining pipeline's components each month. AI-7.1.1.

The monthly retraining-scan job runs this on the cycle's scan results, one per component
in infra/pipeline/retraining.yaml. A result names the component, the scanner that
produced it, the date of the scan, and its findings. The job fails when:
  (1) a component has no result dated in the cycle's month, since an unscanned component
      is the gap this control exists to close,
  (2) a result comes from a scanner other than the one the register names, or
  (3) a result names a component the register does not list.

Each finding becomes a VULN ticket filed against the component that carries it, labeled
with the component and as internal exposure. The VPMP tiering job then sets its tier and
deadline from those labels, as for every other finding (VPMP Sections 1 and 2).

  python retraining_scan.py RESULTS.json CYCLE --tickets tickets.json
CYCLE is the month assessed, as YYYY-MM. Xray's results come from jf docker scan with JSON
output on each image by digest, ACAS's from its monthly scan export, and the provider
components' from the ML Team's review of the provider's advisories for the month.
"""
import json, os, sys
import yaml

REGISTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'retraining.yaml')


def load(path=REGISTER):
    return yaml.safe_load(open(path, encoding='utf-8'))


def assess(reg, results, cycle):
    """Return (tickets, problems) for one month's results."""
    comps = {c['id']: c for c in reg['assessment']['components']}
    problems, tickets, seen = [], [], set()
    for r in results:
        cid = r.get('component')
        if cid not in comps:
            problems.append(f'a result names {cid}, which the retraining register does not list')
            continue
        if r.get('scanner') != comps[cid]['scan']:
            problems.append(f"{cid}: scanned by {r.get('scanner')}, but the register assesses it by {comps[cid]['scan']}")
            continue
        if not str(r.get('scanned_at', '')).startswith(cycle):
            continue
        seen.add(cid)
        for f in r.get('findings') or []:
            tickets.append({
                'summary': f"{f['id']} in {cid} ({f.get('package', 'component')})",
                'component': cid,
                'labels': ['retraining', f'retraining-{cid}', 'exposure-internal'] + (['fix-available'] if f.get('fixed_version') else []),
                'package': f.get('package'),
                'fixed_version': f.get('fixed_version'),
                'discovered': r['scanned_at'],
            })
    for cid in comps:
        if cid not in seen:
            problems.append(f'{cid}: no {comps[cid]["scan"]} result for {cycle}')
    return tickets, problems


def main(argv):
    if len(argv) != 4 or argv[2] != '--tickets':
        sys.exit(__doc__)
    results = json.load(open(argv[0], encoding='utf-8'))
    tickets, problems = assess(load(), results, argv[1])
    json.dump(tickets, open(argv[3], 'w', encoding='utf-8'), indent=1)
    for p in problems:
        print(p)
    print(f'{len(tickets)} findings to file for {argv[1]}, {len(problems)} problems')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
