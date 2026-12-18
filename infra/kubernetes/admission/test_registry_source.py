"""Prove registry_source.py trusts only approved registries and rejects broken lists.

Run from the repository root: python infra/kubernetes/admission/test_registry_source.py
"""
import os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import registry_source as rs  # noqa: E402

D = 'sha256:' + 'a' * 64


def pod(ns, name, containers, owner=None, h=None):
    meta = {'namespace': ns, 'name': name, 'labels': {'pod-template-hash': h} if h else {}}
    if owner:
        meta['ownerReferences'] = [{'kind': owner[0], 'name': owner[1]}]
    return {'metadata': meta, 'status': {'containerStatuses': [{'name': c, 'image': i, 'imageID': iid} for c, i, iid in containers]}}


PODS = [
    pod('analyst-portal', 'portal-7d9f-x1', [
        ('portal', 'artifactory.kestrel.mil/platform/analyst-portal:1.0.0', f'artifactory.kestrel.mil/platform/analyst-portal@{D}'),
        ('istio-proxy', 'mcr.microsoft.com/oss/istio/proxyv2:1.30.1', f'mcr.microsoft.com/oss/istio/proxyv2@{D}')],
        ('ReplicaSet', 'portal-7d9f'), '7d9f'),
    pod('kube-system', 'coredns-1', [('coredns', 'mcr.microsoft.com/oss/kubernetes/coredns:v1.11', f'mcr.microsoft.com/oss/kubernetes/coredns@{D}')]),
    pod('report-index', 'index-0', [('index', 'docker.io/library/nginx:1', f'docker-pullable://docker.io/library/nginx@{D}')], ('StatefulSet', 'index')),
    pod('report-index', 'index-1', [('sidecar', 'mcr.microsoft.com/oss/istio/proxyv2:1.30.1', f'mcr.microsoft.com/oss/istio/proxyv2@{D}')]),
    pod('report-index', 'index-2', [('tool', 'artifactory.kestrel.mil/dockerhub/library/busybox:1', f'artifactory.kestrel.mil/dockerhub/library/busybox@{D}')]),
    pod('report-index', 'index-3', [('app', 'artifactory.kestrel.mil/platform/x:1', 'artifactory.kestrel.mil/platform/x:1')]),
]
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


res = rs.report(PODS, 'mt1-prod', rs.approved(), rs.image_repos())
by = {(r['pod'], r['container']): r for r in res}
expect('an Artifactory image is trusted and recorded against its Deployment',
       by[('portal-7d9f-x1', 'portal')]['trusted'] and by[('portal-7d9f-x1', 'portal')]['workload'] == 'Deployment/portal')
expect('the mesh sidecar is trusted under its own name', by[('portal-7d9f-x1', 'istio-proxy')]['trusted'])
expect('an AKS-managed image in kube-system is trusted', by[('coredns-1', 'coredns')]['trusted'])
expect('a Docker Hub image is untrusted', not by[('index-0', 'index')]['trusted'])
expect('the sidecar image under another name is untrusted', not by[('index-1', 'sidecar')]['trusted'])
expect('a namespace the Docker Hub remote does not serve is untrusted', not by[('index-2', 'tool')]['trusted'])
expect('an image with no digest is untrusted', not by[('index-3', 'app')]['trusted'])
expect('the clean list passes its check', rs.check() == [])

BROKEN = {
    'Microsoft approved in every namespace': ('    namespaces: [kube-system, aks-istio-system, aks-istio-ingress]\n', '    namespaces: all\n'),
    'kube-system left without a runtime entry': ('    namespaces: [kube-system, aks-istio-system, aks-istio-ingress]\n', '    namespaces: [aks-istio-system]\n'),
    'a sidecar admission allows, missing': ('    containers: [istio-proxy, istio-validation]\n', '    containers: [istio-proxy]\n'),
    'Artifactory limited to some namespaces': ('    prefix: artifactory.kestrel.mil/\n    namespaces: all\n', '    prefix: artifactory.kestrel.mil/\n    namespaces: [plat]\n'),
}
orig = open(os.path.join(HERE, 'registries.yaml'), encoding='utf-8').read()
for name, (old, new) in BROKEN.items():
    assert orig.count(old) == 1, f'{name}: the case no longer matches registries.yaml'
    tmp = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(INFRA, 'kubernetes', 'admission'), os.path.join(tmp, 'kubernetes', 'admission'))
        shutil.copytree(os.path.join(INFRA, 'artifactory'), os.path.join(tmp, 'artifactory'))
        open(os.path.join(tmp, 'kubernetes', 'admission', 'registries.yaml'), 'w', encoding='utf-8').write(orig.replace(old, new))
        expect(f'rejected: {name}', rs.check(tmp) != [])
    finally:
        shutil.rmtree(tmp)

if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{8 + len(BROKEN)} cases passed')
