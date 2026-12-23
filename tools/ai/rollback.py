"""Cut a model's serving traffic back to its previous certified version. AI-8.14.1, under
AISP Section 7 and tools/ai/kill-switch.yaml.

Each first-party model in ML Prod serves as a blue-green pair of KServe InferenceServices
behind one Istio VirtualService. The live side carries all traffic, and the warm side
holds the prior certified version at one replica. A rollback moves the weight, so no
pipeline runs and nothing is loaded.

The target is the newest version older than the live one that the application inventory
certified for the cloud environment and that Artifactory still marks kestrel.certified.
The registry file is the Artifactory property search for the model's versions, as JSON:
[{"version": "3", "certified": true}, ...]. The rollback is refused when the model is
vendor-hosted, when no such version exists, when the target was withdrawn, or when the
warm side does not hold the target, since loading it there is a release, not a rollback.

It prints the VirtualService merge patch, the target's serving configuration, and the
minutes the model's mission criticality allows. The operator applies the patch with
kubectl patch virtualservice <model> -n ml-serving --type merge --patch-file FILE.

Run from the repository root:
    python tools/ai/rollback.py MODEL --live VERSION --live-side blue|green --warm VERSION --registry FILE
It exits 0 with the patch, 1 on bad input, and 2 when it refuses.
"""
import argparse, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def load():
    models = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['models']
    reg = yaml.safe_load(open(os.path.join(HERE, 'kill-switch.yaml'), encoding='utf-8'))['rollback']
    return models, reg


def order(v):
    """Versions are numbered in sequence, so compare them as numbers where they are."""
    s = str(v)
    return (0, int(s), s) if s.isdigit() else (1, 0, s)


def plan(model_id, live, live_side, warm, registry, models=None, reg=None):
    if models is None or reg is None:
        models, reg = load()
    m = models.get(model_id)
    if m is None:
        raise ValueError(f'{model_id} is not a model in the application inventory')
    if live_side not in ('blue', 'green'):
        raise ValueError('the live side is blue or green')
    if m.get('origin') != 'first-party':
        return None, f"{model_id} is vendor-hosted. {reg['hosted']}"
    still = {str(r['version']) for r in registry if r.get('certified') is True}
    certified = [v for v in m.get('versions') or [] if 'cloud' in (v.get('environments') or [])]
    older = sorted((v for v in certified if order(v['version']) < order(live)), key=lambda v: order(v['version']))
    if not older:
        return None, f'{model_id} has no certified cloud version older than {live}'
    target = older[-1]
    if str(target['version']) not in still:
        return None, f"{model_id} version {target['version']} was withdrawn from the registry, so it is never reloaded"
    if str(target['version']) != str(warm):
        return None, f"the warm side holds {warm}, not the rollback target {target['version']}, and loading it there is a release"
    warm_side = 'green' if live_side == 'blue' else 'blue'
    patch = {'spec': {'http': [{'route': [
        {'destination': {'host': f'{model_id}-{warm_side}-predictor'}, 'weight': 100},
        {'destination': {'host': f'{model_id}-{live_side}-predictor'}, 'weight': 0},
    ]}]}}
    minutes = reg['recovery_minutes'].get(m.get('mission_criticality'))
    return {'model': model_id, 'from': str(live), 'to': str(target['version']), 'artifact': target.get('artifact'),
            'serving_config': target.get('serving_config'), 'recovery_minutes': minutes,
            'certification': target.get('certification'), 'patch': patch}, None


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--live', required=True)
    ap.add_argument('--live-side', required=True)
    ap.add_argument('--warm', required=True)
    ap.add_argument('--registry', required=True)
    a = ap.parse_args(argv)
    try:
        registry = json.load(open(a.registry, encoding='utf-8'))
        result, refusal = plan(a.model, a.live, a.live_side, a.warm, registry)
    except (OSError, ValueError) as e:
        print(e)
        return 1
    if refusal:
        print(f'refused: {refusal}')
        return 2
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
