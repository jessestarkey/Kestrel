"""Validate a supplier's SBOM and prepare it for Dependency-Track. AP-2.12.1, under ASP Section 3.

The supplier deliveries project's intake job (infra/pipeline/templates/vendor-sbom.gitlab-ci.yml)
runs this on each document the supply chain lead commits. It checks the document against
the acceptance criteria in tools/suppliers/sboms.yaml:
  (1) a CycloneDX or SPDX version the criteria list
  (2) it names the product version it describes, which must be the version delivered
  (3) every component carries a version, a package URL or CPE, and an accepted hash
  (4) every component declares its own dependencies, even an empty list, and is
      reachable from the product, so the graph is transitive rather than a flat list
An accepted SPDX document is converted to CycloneDX 1.6, which Dependency-Track ingests.
The job then loads the CycloneDX file as the product's fielded project, tagged vendor and
with the product's VPMP tags, and commits the intake record this script prints.

Usage: python sbom_intake.py FILE PRODUCT VERSION [--out bom.cdx.json]
Prints the intake record as JSON. Exits 1 when the document is rejected.
"""
import argparse, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REGISTER = yaml.safe_load(open(os.path.join(HERE, 'sboms.yaml'), encoding='utf-8'))
CRIT = REGISTER['criteria']
SPDX_ALG = {'SHA256': 'SHA-256', 'SHA384': 'SHA-384', 'SHA512': 'SHA-512'}


def reachable(root, edges):
    seen, todo = set(), [root]
    while todo:
        n = todo.pop()
        for m in edges.get(n, []):
            if m not in seen:
                seen.add(m)
                todo.append(m)
    return seen


def check_cyclonedx(doc, version):
    out = []
    if str(doc.get('specVersion')) not in CRIT['formats']['CycloneDX']:
        out.append(f'CycloneDX {doc.get("specVersion")} is not an accepted version')
    root = (doc.get('metadata') or {}).get('component') or {}
    if not root.get('bom-ref') or not root.get('version'):
        out.append('the document does not name the product and version it describes')
    elif str(root['version']) != str(version):
        out.append(f'the document describes version {root["version"]}, not the {version} delivered')
    comps = doc.get('components') or []
    if not comps:
        out.append('the document lists no components')
    for c in comps:
        name = c.get('bom-ref') or c.get('name') or '(unnamed)'
        if not c.get('version'):
            out.append(f'{name}: has no version')
        if not (c.get('purl') or c.get('cpe')):
            out.append(f'{name}: has neither a package URL nor a CPE')
        if not any(h.get('alg') in CRIT['hashes'] for h in c.get('hashes') or []):
            out.append(f'{name}: has no {", ".join(CRIT["hashes"])} hash')
    edges = {d.get('ref'): d.get('dependsOn') or [] for d in doc.get('dependencies') or []}
    refs = {c.get('bom-ref') for c in comps}
    undeclared = sorted(r for r in refs if r not in edges)
    if undeclared:
        out.append(f'the dependency graph lists only part of the product: {len(undeclared)} components declare no dependencies of their own, '
                   'so the transitive components may be missing')
    elif root.get('bom-ref'):
        lost = refs - reachable(root['bom-ref'], edges)
        if lost:
            out.append(f'{len(lost)} components are not reachable from the product in the dependency graph')
    return out


def check_spdx(doc, version):
    out = []
    if doc.get('spdxVersion') not in CRIT['formats']['SPDX']:
        out.append(f'{doc.get("spdxVersion")} is not an accepted SPDX version')
    pkgs = {p.get('SPDXID'): p for p in doc.get('packages') or []}
    described = doc.get('documentDescribes') or [r['relatedSpdxElement'] for r in doc.get('relationships') or []
                                                 if r.get('relationshipType') == 'DESCRIBES']
    root = pkgs.get(described[0]) if described else None
    if not root:
        out.append('the document does not name the product and version it describes')
    elif str(root.get('versionInfo')) != str(version):
        out.append(f'the document describes version {root.get("versionInfo")}, not the {version} delivered')
    comps = [p for k, p in pkgs.items() if not root or k != root.get('SPDXID')]
    if not comps:
        out.append('the document lists no components')
    for p in comps:
        name = p.get('SPDXID')
        if not p.get('versionInfo'):
            out.append(f'{name}: has no version')
        if not any(r.get('referenceType') in ('purl', 'cpe23Type', 'cpe22Type') for r in p.get('externalRefs') or []):
            out.append(f'{name}: has neither a package URL nor a CPE')
        if not any(SPDX_ALG.get(c.get('algorithm')) in CRIT['hashes'] for c in p.get('checksums') or []):
            out.append(f'{name}: has no {", ".join(CRIT["hashes"])} hash')
    edges, declared = {}, set()
    for r in doc.get('relationships') or []:
        if r.get('relationshipType') in ('DEPENDS_ON', 'CONTAINS'):
            declared.add(r['spdxElementId'])
            if r.get('relatedSpdxElement') != 'NONE':
                edges.setdefault(r['spdxElementId'], []).append(r['relatedSpdxElement'])
    undeclared = [p['SPDXID'] for p in comps if p['SPDXID'] not in declared]
    if undeclared:
        out.append(f'the dependency graph lists only part of the product: {len(undeclared)} components declare no dependencies of their own, '
                   'so the transitive components may be missing')
    elif root:
        lost = {p['SPDXID'] for p in comps} - reachable(root['SPDXID'], edges)
        if lost:
            out.append(f'{len(lost)} components are not reachable from the product in the dependency graph')
    return out


def spdx_to_cyclonedx(doc):
    """The accepted SPDX document as the CycloneDX 1.6 Dependency-Track loads."""
    pkgs = {p['SPDXID']: p for p in doc['packages']}
    root_id = (doc.get('documentDescribes') or [r['relatedSpdxElement'] for r in doc['relationships'] if r['relationshipType'] == 'DESCRIBES'])[0]

    def comp(p):
        c = {'type': 'library', 'bom-ref': p['SPDXID'], 'name': p.get('name'), 'version': p.get('versionInfo'),
             'hashes': [{'alg': SPDX_ALG[h['algorithm']], 'content': h['checksumValue']} for h in p.get('checksums') or [] if h['algorithm'] in SPDX_ALG]}
        for r in p.get('externalRefs') or []:
            if r.get('referenceType') == 'purl':
                c['purl'] = r['referenceLocator']
            elif r.get('referenceType', '').startswith('cpe'):
                c['cpe'] = r['referenceLocator']
        return c

    edges = {k: [] for k in pkgs}
    for r in doc['relationships']:
        if r['relationshipType'] in ('DEPENDS_ON', 'CONTAINS') and r['relatedSpdxElement'] != 'NONE':
            edges[r['spdxElementId']].append(r['relatedSpdxElement'])
    root = comp(pkgs[root_id])
    root['type'] = 'application'
    return {'bomFormat': 'CycloneDX', 'specVersion': '1.6', 'version': 1,
            'metadata': {'component': root, 'properties': [{'name': 'kestrel:converted-from', 'value': doc['spdxVersion']}]},
            'components': [comp(p) for k, p in pkgs.items() if k != root_id],
            'dependencies': [{'ref': k, 'dependsOn': v} for k, v in edges.items()]}


def intake(doc, version):
    """(format, problems, the CycloneDX document to load or None)."""
    if doc.get('bomFormat') == 'CycloneDX':
        fmt, wrong = f'CycloneDX {doc.get("specVersion")}', check_cyclonedx(doc, version)
        return fmt, wrong, None if wrong else doc
    if 'spdxVersion' in doc:
        fmt, wrong = doc['spdxVersion'], check_spdx(doc, version)
        return fmt, wrong, None if wrong else spdx_to_cyclonedx(doc)
    return 'unknown', ['the document is neither CycloneDX nor SPDX JSON'], None


def project_name(product, register=REGISTER):
    """The Dependency-Track project, named for the product's intake record as KESTREL's own are."""
    if product in (register.get('products') or {}):
        inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))['applications']
        rec = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'jira', 'records', inv[product]['intake']), encoding='utf-8'))
        return str(rec['record'])
    if product in (register.get('pending_records') or {}):
        return product
    raise SystemExit(f'{product} is not a product in tools/suppliers/sboms.yaml')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('product')
    ap.add_argument('version')
    ap.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    doc = json.load(open(a.file, encoding='utf-8'))
    fmt, wrong, cdx = intake(doc, a.version)
    comps = len(cdx['components']) if cdx else None
    record = {'product': a.product, 'project': project_name(a.product), 'version': a.version, 'format': fmt,
              'result': 'rejected' if wrong else 'accepted'}
    if wrong:
        record['reasons'] = wrong
    else:
        record['components'] = comps
        if a.out:
            json.dump(cdx, open(a.out, 'w', encoding='utf-8'))
    print(json.dumps(record, indent=2))
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
