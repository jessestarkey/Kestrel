"""Validate a supplier's VEX statements and turn the sound ones into attributed suppressions.
AP-2.12.3, under ASP Section 3.

A supplier's exploitability statement is an assertion, not evidence, and KESTREL owns the
risk decision. So a statement is applied only when:
  (1) the document describes a product version KESTREL fields, the version its accepted
      SBOM in tools/suppliers/sboms.yaml covers
  (2) the statement names a vulnerability Dependency-Track actually matched in that
      product, on the component the statement names
  (3) its state is not_affected with one of CycloneDX's justifications, or
      false_positive, and it explains itself in detail
A statement that passes becomes a Dependency-Track analysis of NOT_AFFECTED or
FALSE_POSITIVE, suppressed, whose details name the supplier, the document, and the
supplier's own words. Every other statement is refused with its reason, and a finding
with no statement stays open, since supplier silence is not a suppression. The VPMP
clock on a suppressed finding's ticket is closed only by the ticket's own workflow.

Usage: python vex_intake.py VEX.json PRODUCT FINDINGS.json [--apply]
FINDINGS.json is GET /api/v1/finding/project/{uuid} for the product's project. --apply
sends each analysis with PUT /api/v1/analysis as the vendor-intake account.
"""
import argparse, json, os, sys, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
JUSTIFICATIONS = {'code_not_present', 'code_not_reachable', 'requires_configuration', 'requires_dependency', 'requires_environment',
                  'protected_by_compiler', 'protected_at_runtime', 'protected_at_perimeter', 'protected_by_mitigating_control'}
SUPPRESS = {'not_affected': 'NOT_AFFECTED', 'false_positive': 'FALSE_POSITIVE'}


def fielded_version(product, register):
    """The version an accepted SBOM covers for the product, or None."""
    entry = (register.get('products') or {}).get(product) or (register.get('pending_records') or {}).get(product) or {}
    rec = next((i for i in register.get('intakes') or [] if i['id'] == entry.get('intake') and i['result'] == 'accepted'), None)
    return str(rec['version']) if entry.get('status') == 'sbom' and rec else None


def purl_of(ref):
    """A statement's affects ref, as the package URL it names."""
    ref = str(ref)
    if '#' in ref:
        ref = ref.split('#', 1)[1]
    return ref


def decide(vex, product, findings, register, supplier):
    """(analyses to apply, refused statements with their reasons)."""
    version = fielded_version(product, register)
    described = str(((vex.get('metadata') or {}).get('component') or {}).get('version'))
    doc = vex.get('serialNumber') or 'unnumbered VEX'
    issued = (vex.get('metadata') or {}).get('timestamp', 'an undated document')
    matched = {(f['vulnerability']['vulnId'], f['component'].get('purl')): f for f in findings}
    apply, refused = [], []
    for v in vex.get('vulnerabilities') or []:
        vid, a = v.get('id'), v.get('analysis') or {}
        state, why = a.get('state'), []
        if version is None:
            why.append(f'{product} has no accepted SBOM, so no version of it is fielded under intake')
        elif described != version:
            why.append(f'the document describes version {described}, and KESTREL fields {version}')
        targets = [matched.get((vid, purl_of(x.get('ref')))) for x in v.get('affects') or []]
        if not targets or not all(targets):
            why.append('it names a component Dependency-Track did not match this vulnerability to')
        if state not in SUPPRESS:
            why.append(f'state {state} suppresses nothing, so the finding stays on its clock')
        elif state == 'not_affected' and a.get('justification') not in JUSTIFICATIONS:
            why.append('not_affected needs one of CycloneDX\'s justifications')
        if not str(a.get('detail', '')).strip():
            why.append('it gives no detail a reviewer can check')
        if why:
            refused.append({'vulnerability': vid, 'state': state, 'reasons': why})
            continue
        for f in targets:
            req = {'project': f['component'].get('project'),
                   'component': f['component']['uuid'], 'vulnerability': f['vulnerability']['uuid'],
                   'analysisState': SUPPRESS[state],
                   'analysisDetails': f'Supplier statement from {supplier}, {doc} of {issued}: {a["detail"]}',
                   'comment': f'Applied from {supplier}\'s VEX under AP-2.12.3. The statement is the supplier\'s assertion, accepted by KESTREL as its risk decision.',
                   'isSuppressed': True}
            if state == 'not_affected':
                req['analysisJustification'] = a['justification'].upper()
            apply.append(req)
    return apply, refused


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('vex')
    ap.add_argument('product')
    ap.add_argument('findings')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args(argv)
    register = yaml.safe_load(open(os.path.join(HERE, 'sboms.yaml'), encoding='utf-8'))
    entry = (register.get('products') or {}).get(a.product) or (register.get('pending_records') or {}).get(a.product) or {}
    suppliers = yaml.safe_load(open(os.path.join(HERE, 'suppliers.yaml'), encoding='utf-8'))['suppliers']
    supplier = suppliers.get(entry.get('supplier'), {}).get('name', entry.get('supplier'))
    apply, refused = decide(json.load(open(a.vex, encoding='utf-8')), a.product, json.load(open(a.findings, encoding='utf-8')), register, supplier)
    if a.apply:
        token = os.environ['DTRACK_ACCESS_TOKEN']
        for req in apply:
            r = urllib.request.Request(os.environ['DTRACK_URL'] + '/api/v1/analysis', json.dumps(req).encode(), method='PUT',
                                       headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
            urllib.request.urlopen(r, timeout=30).read()
    print(json.dumps({'product': a.product, 'accepted': len(apply), 'refused': refused}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
