"""Build the enriched record of a release candidate's SBOM. AP-2.11.2, under ASP Section 3.

Dependency-Track has already correlated the SBOM against NVD, GitHub Security Advisories,
and OSV when this runs. The script joins three things into one record per component:

  - the component as the SBOM lists it, by package URL and version
  - the license Dependency-Track resolved for it, with the ASP's decision on that license
    from infra/policy/dependencies/criteria.yaml: accepted, counsel review, refused where
    served, or unknown, which the ASP refuses
  - every vulnerability Dependency-Track matched to it, with its source, severity, and the
    program's recorded analysis, if any

The record is incomplete, and the job fails, when a component the SBOM lists is missing
from Dependency-Track's project, since a component that was never correlated cannot be
said to carry no exposure. The record goes into the release bundle beside the SBOM, keyed
to the same image digest.

Usage: sbom_enrichment.py --sbom sbom.cdx.json --components components.json --findings findings.json
                          --image-ref image-ref.txt --out sbom-enrichment.json [--root DIR]
"""
import argparse, json, os, sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def license_of(c):
    lic = c.get('resolvedLicense') or {}
    return lic.get('licenseId') or c.get('license') or None


def decision(lic, licenses):
    if not lic:
        return 'unknown'
    for d in ('accepted', 'counsel_review', 'refused_where_served'):
        if lic in licenses.get(d, []):
            return d
    return 'unknown'


def enrich(sbom, components, findings, licenses, image):
    by_purl = {c.get('purl'): c for c in components if c.get('purl')}
    vulns = {}
    for f in findings:
        purl = (f.get('component') or {}).get('purl')
        v, a = f.get('vulnerability') or {}, f.get('analysis') or {}
        vulns.setdefault(purl, []).append({'id': v.get('vulnId'), 'source': v.get('source'), 'severity': v.get('severity'),
                                           'analysis': a.get('state') or 'NOT_SET', 'suppressed': bool(a.get('isSuppressed'))})
    out, missing = [], []
    for c in sbom.get('components') or []:
        purl = c.get('purl')
        if not purl:
            continue
        dt = by_purl.get(purl)
        if dt is None:
            missing.append(purl)
            continue
        lic = license_of(dt)
        out.append({'purl': purl, 'name': c.get('name'), 'version': c.get('version'), 'license': lic,
                    'license_decision': decision(lic, licenses), 'vulnerabilities': sorted(vulns.get(purl, []), key=lambda x: str(x['id']))})
    summary = {'components': len(out),
               'with_vulnerabilities': sum(1 for c in out if c['vulnerabilities']),
               'vulnerabilities': sum(len(c['vulnerabilities']) for c in out),
               'license_decisions': {d: sum(1 for c in out if c['license_decision'] == d)
                                     for d in ('accepted', 'counsel_review', 'refused_where_served', 'unknown')}}
    return {'image': image, 'digest': image.split('@', 1)[1] if '@' in image else '', 'summary': summary,
            'components': out, 'not_correlated': missing}


def main(argv=None):
    ap = argparse.ArgumentParser()
    for a in ('--sbom', '--components', '--findings', '--image-ref', '--out'):
        ap.add_argument(a, required=True)
    ap.add_argument('--root', default=ROOT)
    a = ap.parse_args(argv)
    licenses = yaml.safe_load(open(os.path.join(a.root, 'infra', 'policy', 'dependencies', 'criteria.yaml'), encoding='utf-8'))['licenses']
    rec = enrich(json.load(open(a.sbom, encoding='utf-8')), json.load(open(a.components, encoding='utf-8')),
                 json.load(open(a.findings, encoding='utf-8')), licenses, open(a.image_ref, encoding='utf-8').read().strip())
    json.dump(rec, open(a.out, 'w', encoding='utf-8'), indent=1)
    s = rec['summary']
    print(f"{rec['digest']}: {s['components']} components, {s['vulnerabilities']} vulnerabilities across "
          f"{s['with_vulnerabilities']}, licenses {s['license_decisions']}")
    if rec['not_correlated']:
        print('not correlated by Dependency-Track: ' + ', '.join(rec['not_correlated']))
        return 1
    if not rec['digest'].startswith('sha256:'):
        print('the image must be named by digest')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
