"""Gather the lineage report's inputs for one cluster. AP-2.14.2.

For each image KESTREL built that the cluster runs, it reads back the image's lineage
attestation (AP-2.14.1) with Cosign by digest, which verifies it against the pipeline's
public key, and records the owning team from the namespace's kestrel.mil/team label. For
each approved base in infra/images/containers/base-images.yaml, it asks Artifactory for
every tag's manifest with an AQL query, and records the newest digest as current and
each digest's creation date. A manifest's sha256 checksum is the image digest.

  python lineage_inputs.py PODS.json --records lineage-records.json --current base-current.json

The JFrog CLI signs in with the job's GitLab ID token, as the dependency review job does.
"""
import base64, json, os, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
HOST = 'artifactory.kestrel.mil'
TYPE = 'https://kestrel.mil/attestations/base-image-lineage/v1'
KEY = os.path.join(INFRA, 'crypto', 'signing', 'devtest-signing.pub')


def built_images(pods, ns_labels):
    """Each KESTREL-built image digest running here, with its owning team label."""
    out = {}
    for p in pods:
        team = ns_labels.get(p['metadata']['namespace'], {}).get('kestrel.mil/team', 'unowned')
        for cs in (p.get('status') or {}).get('containerStatuses') or []:
            ref = (cs.get('imageID') or '').split('://')[-1]
            if ref.startswith(f'{HOST}/platform/') and '@sha256:' in ref:
                out.setdefault(ref, team)
    return out


def predicate(cosign_output):
    """The lineage predicate from cosign verify-attestation's output, one envelope per line."""
    for line in cosign_output.splitlines():
        if line.strip():
            stmt = json.loads(base64.b64decode(json.loads(line)['payload']))
            if stmt.get('predicateType') == TYPE:
                return stmt['predicate']
    return None


def aql(name):
    """The AQL query for every tag manifest of one base, in its Artifactory repository."""
    path = name.split('/', 1)[1]
    repo, _, image = path.partition('/')
    # A remote's cached copies live in its -cache repository.
    repo = repo if repo == 'platform' else f'{repo}-cache'
    return ('items.find({"repo":"%s","path":{"$match":"%s/*"},"name":"manifest.json"})'
            '.include("path","created","sha256")' % (repo, image))


def current(name, results):
    rows = sorted(results, key=lambda r: r['created'])
    return {'digest': f"sha256:{rows[-1]['sha256']}" if rows else None,
            'published': {f"sha256:{r['sha256']}": r['created'][:10] for r in rows}}


def main(argv):
    o = dict(zip(argv[1::2], argv[2::2]))
    pods = json.load(open(argv[0], encoding='utf-8'))
    nss = json.load(open(os.path.join(os.path.dirname(argv[0]), 'namespaces.json'), encoding='utf-8'))['items']
    labels = {n['metadata']['name']: n['metadata'].get('labels') or {} for n in nss}
    records = []
    for ref, team in sorted(built_images(pods['items'], labels).items()):
        r = subprocess.run(['cosign', 'verify-attestation', '--key', KEY, '--insecure-ignore-tlog', '--type', TYPE, ref],
                           capture_output=True, text=True)
        pred = predicate(r.stdout) if r.returncode == 0 else None
        if pred is None:
            pred = {'image': ref, 'base': {'name': 'none recorded', 'digest': None, 'problems': ['no verified lineage']}, 'stage_bases': []}
        records.append({'owner': team, 'lineage': pred})
    bases = yaml.safe_load(open(os.path.join(INFRA, 'images', 'containers', 'base-images.yaml'), encoding='utf-8'))
    names = list(bases['upstream']) + [i['published'] for i in bases['images'].values()]
    cur = {}
    for n in names:
        out = subprocess.run(['jf', 'rt', 'curl', '-s', '-XPOST', '/api/search/aql', '-H', 'Content-Type: text/plain', '-d', aql(n)],
                             capture_output=True, text=True, check=True).stdout
        cur[n] = current(n, json.loads(out).get('results', []))
    json.dump(records, open(o['--records'], 'w', encoding='utf-8'), indent=1)
    json.dump(cur, open(o['--current'], 'w', encoding='utf-8'), indent=1)
    print(f'{len(records)} running images and {len(cur)} approved bases gathered')


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    main(sys.argv[1:])
