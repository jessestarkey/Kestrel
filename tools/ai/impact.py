"""Resolve a model, or one version of it, to every use case it affects. GV-4.1.4.

A model change, a retraining, a vulnerability in a model, or a model's retirement starts
here. The answer names each current use case that runs the model, the version it runs,
its tier, its sponsor, and the board decision that approved it, so the change request
and any incident record reach every sponsor whose use case is affected. The AI/ML
Governance Charter's Section 1 describes the linkage.

Run from the repository root:
    python tools/ai/impact.py MODEL [VERSION] [--register use-cases.yaml]
"""
import argparse, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def affected(reg, model, version=None):
    out = []
    for u in reg['use_cases']:
        if u.get('status') == 'retired':
            continue
        runs = (u.get('runs_on') or {}).get(model)
        if runs is None or (version and str(runs) != version):
            continue
        out.append({'id': u['id'], 'name': u['name'], 'version': runs, 'tier': u['tier'],
                    'sponsor': u['sponsor'], 'decision': u.get('decision', 'none yet'), 'status': u['status']})
    order = {'High': 0, 'Moderate': 1, 'Low': 2}
    return sorted(out, key=lambda x: (order.get(x['tier'], 3), x['id']))


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument('model')
    p.add_argument('version', nargs='?')
    p.add_argument('--register', default=os.path.join(HERE, 'use-cases.yaml'))
    a = p.parse_args(argv)
    reg = yaml.safe_load(open(a.register, encoding='utf-8'))
    if a.model not in (reg.get('models') or {}):
        print(f'{a.model} is not a model in the inventory')
        return 2
    rows = affected(reg, a.model, a.version)
    for r in rows:
        print(f"{r['id']} {r['name']}: runs {a.model} at {r['version']}, {r['tier']}, sponsor {r['sponsor']}, {r['status']} under {r['decision']}")
    print(f"{len(rows)} current use cases affected by {a.model}{' ' + a.version if a.version else ''}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
