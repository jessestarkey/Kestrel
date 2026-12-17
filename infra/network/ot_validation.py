"""Build and compare the ground segment's segmentation validation matrix. NE-1.6.6.

The matrix holds one expected result for every ordered pair of places at a site and every
application the model names, plus one the model never allows. A place is a zone, a DMZ
component, or the data center beyond the DMZ, which no conduit may reach. A case is
allow only when an active conduit rule carries that application between those places.

Fleet Operations runs every case against a site's firewall with its policy test in each
maintenance window, and against the spare station and the simulator before a site's
rules change. --compare reads those results and fails on any case that differs from the
model, naming each boundary that did not hold and each case that was not run.

Run from the repository root:
    python infra/network/ot_validation.py [--model ot-zones.yaml] > matrix.csv
    python infra/network/ot_validation.py --compare results.csv [--model ot-zones.yaml]
"""
import argparse, csv, io, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CANARY = 'telnet'
COLUMNS = ['site', 'from', 'to', 'application', 'expected']


def places(model):
    out = list(model['zones']) + [c['id'] for c in model['dmz']['components']]
    return out + ['datacenter']


def allowed(model):
    """Every (from, to, application) an active conduit rule permits."""
    out = set()
    for c in model['conduits']:
        if c.get('active', True) is False:
            continue
        for r in c['rules']:
            frm = r['from'] if isinstance(r['from'], list) else [r['from']]
            to = r['to'] if isinstance(r['to'], list) else [r['to']]
            frm = [r['dmz_component'] if z == 'it-ot-dmz' else z for z in frm]
            to = [r['dmz_component'] if z == 'it-ot-dmz' else z for z in to]
            out |= {(f, t, a) for f in frm for t in to for a in r['applications']}
    return out


def matrix(model):
    ok = allowed(model)
    apps = sorted({a for c in model['conduits'] for r in c['rules'] for a in r['applications']} | {CANARY})
    rows = []
    for s in model['sites']:
        for f in places(model):
            for t in places(model):
                if f == t:
                    continue
                for a in apps:
                    rows.append({'site': s['id'], 'from': f, 'to': t, 'application': a,
                                 'expected': 'allow' if (f, t, a) in ok else 'deny'})
    return rows


def compare(rows, results):
    got = {(r['site'], r['from'], r['to'], r['application']): r['result'].strip().lower() for r in results}
    problems = []
    for r in rows:
        k = (r['site'], r['from'], r['to'], r['application'])
        if k not in got:
            problems.append(f'{r["site"]}: {r["from"]} to {r["to"]} over {r["application"]} was not tested')
        elif got[k] != r['expected']:
            what = 'the boundary did not hold' if got[k] == 'allow' else 'an authorized conduit is blocked'
            problems.append(f'{r["site"]}: {r["from"]} to {r["to"]} over {r["application"]} gave {got[k]}, expected {r["expected"]}: {what}')
    return problems


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument('--model', default=os.path.join(HERE, 'ot-zones.yaml'))
    p.add_argument('--compare')
    a = p.parse_args(argv)
    model = yaml.safe_load(open(a.model, encoding='utf-8'))
    rows = matrix(model)
    if not a.compare:
        out = io.StringIO()
        w = csv.DictWriter(out, COLUMNS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        sys.stdout.write(out.getvalue())
        return 0
    problems = compare(rows, list(csv.DictReader(open(a.compare, encoding='utf-8'))))
    if problems:
        print('\n'.join(problems))
        return 1
    allow = sum(r['expected'] == 'allow' for r in rows)
    print(f'{len(rows)} cases match the model: {allow} allowed through conduits, {len(rows) - allow} denied')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
