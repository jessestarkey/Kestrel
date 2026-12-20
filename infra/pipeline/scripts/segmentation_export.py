"""Export every spoke's network security group and each production cluster's network
policies, for the segmentation drift scan. NE-1.5.5.

The network-drift template's segmentation job runs this on the release runner. It signs
in with the job's workload identity through runtime_export.py's helpers, and writes:

  nsgs.json                   each spoke's nsg-<spoke>, read through Azure Resource Manager
  policies-<spoke>.json       a cluster's network policies, for each cluster whose API
                              server variables (KUBE_API_<spoke>) the job has

The runner identity needs Reader on each spoke's network resource group and Azure
Kubernetes Service RBAC Reader on each cluster. A spoke it cannot read is left out, and
segmentation_drift.py reports it as unread.

Run in a job: python3.12 segmentation_export.py OUTDIR
"""
import glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runtime_export import AKS_SCOPE, get, kube, token  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ARM = 'https://management.usgovcloudapi.net'
API_VERSION = '2024-05-01'


def spokes():
    """Each spoke the landing zone builds, with its subscription."""
    out = {}
    lz = os.path.join(ROOT, 'infra', 'landing-zone')
    for f in glob.glob(os.path.join(lz, 'spokes', '*.tfvars')) + [os.path.join(lz, 'recovery-keys', 'kestrel.auto.tfvars')]:
        t = open(f, encoding='utf-8').read()
        sub = re.search(r'^subscription_id\s*=\s*"([^"]+)"', t, re.M)
        name = re.search(r'^name\s*=\s*"([^"]+)"', t, re.M)
        if sub:
            out[name.group(1) if name else 'recovery-keys'] = sub.group(1)
    return out


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    arm = token(f'{ARM}/.default')
    nsgs = []
    for spoke, sub in sorted(spokes().items()):
        url = (f'{ARM}/subscriptions/{sub}/resourceGroups/rg-{spoke}-network/providers/Microsoft.Network/'
               f'networkSecurityGroups/nsg-{spoke}?api-version={API_VERSION}')
        try:
            nsgs.append(get(url, arm))
        except Exception as e:  # noqa: BLE001, the drift scan reports the spoke as unread
            print(f'{spoke}: network security group not read: {e}')
    json.dump({'items': nsgs}, open(os.path.join(outdir, 'nsgs.json'), 'w', encoding='utf-8'), indent=1)
    clusters = []
    k = token(AKS_SCOPE)
    for spoke in sorted(spokes()):
        s = spoke.replace('-', '_')
        if not os.environ.get(f'KUBE_API_{s}'):
            continue
        os.environ['KUBE_API'], os.environ['KUBE_CA'] = os.environ[f'KUBE_API_{s}'], os.environ[f'KUBE_CA_{s}']
        items = kube('/apis/networking.k8s.io/v1/networkpolicies', k)
        json.dump({'items': items}, open(os.path.join(outdir, f'policies-{spoke}.json'), 'w', encoding='utf-8'), indent=1)
        clusters.append(spoke)
    print(f"{len(nsgs)} network security groups and the network policies of {', '.join(clusters) or 'no cluster'} exported")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: segmentation_export.py OUTDIR')
    main(sys.argv[1])
