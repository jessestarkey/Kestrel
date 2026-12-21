"""Prove vendor SBOM intake, VEX intake, supplier actions, and the register check do what ASP
Section 3 says.

The first part feeds sbom_intake.py small CycloneDX and SPDX documents, good and broken,
vex_intake.py a supplier VEX against Dependency-Track findings, and supplier_actions.py a
set of tickets. The second writes broken copies of the register and the files it is held
to into a copy of the repository, and expects check_sboms.py to refuse each.
Run from the repository root: python tools/suppliers/test_check_sboms.py
"""
import copy, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import sbom_intake, supplier_actions, vendor_tags, vex_intake

H = [{'alg': 'SHA-256', 'content': '0' * 64}]
CDX = {'bomFormat': 'CycloneDX', 'specVersion': '1.6',
       'metadata': {'component': {'bom-ref': 'jira', 'name': 'jira', 'version': '10.3'}},
       'components': [{'bom-ref': 'a', 'name': 'a', 'version': '1.0', 'purl': 'pkg:maven/org.a/a@1.0', 'hashes': H},
                      {'bom-ref': 'b', 'name': 'b', 'version': '2.0', 'purl': 'pkg:maven/org.b/b@2.0', 'hashes': H}],
       'dependencies': [{'ref': 'jira', 'dependsOn': ['a']}, {'ref': 'a', 'dependsOn': ['b']}, {'ref': 'b', 'dependsOn': []}]}
SPDX = {'spdxVersion': 'SPDX-2.3', 'documentDescribes': ['SPDXRef-splunk'],
        'packages': [{'SPDXID': 'SPDXRef-splunk', 'name': 'splunk', 'versionInfo': '9.4'},
                     {'SPDXID': 'SPDXRef-c', 'name': 'c', 'versionInfo': '3.1', 'checksums': [{'algorithm': 'SHA256', 'checksumValue': '1' * 64}],
                      'externalRefs': [{'referenceType': 'purl', 'referenceLocator': 'pkg:pypi/c@3.1'}]}],
        'relationships': [{'spdxElementId': 'SPDXRef-splunk', 'relationshipType': 'DEPENDS_ON', 'relatedSpdxElement': 'SPDXRef-c'},
                          {'spdxElementId': 'SPDXRef-c', 'relationshipType': 'DEPENDS_ON', 'relatedSpdxElement': 'NONE'}]}
checks = []


def broken(doc, fn):
    d = copy.deepcopy(doc)
    fn(d)
    return d


fmt, wrong, out = sbom_intake.intake(CDX, '10.3')
checks += [('a complete CycloneDX SBOM is accepted', not wrong and out is CDX and fmt == 'CycloneDX 1.6')]
cases = {
    'a direct-only graph': broken(CDX, lambda d: d.update(dependencies=[{'ref': 'jira', 'dependsOn': ['a', 'b']}])),
    'a component with no hash': broken(CDX, lambda d: d['components'][1].pop('hashes')),
    'a component with no package URL or CPE': broken(CDX, lambda d: d['components'][0].pop('purl')),
    'an SBOM for another version': broken(CDX, lambda d: d['metadata']['component'].update(version='10.2')),
    'a component unreachable from the product': broken(CDX, lambda d: d['dependencies'][1].update(dependsOn=[])),
    'a CycloneDX version the criteria do not list': broken(CDX, lambda d: d.update(specVersion='1.2')),
}
for name, doc in cases.items():
    checks.append((f'intake rejects {name}', bool(sbom_intake.intake(doc, '10.3')[1])))
fmt, wrong, out = sbom_intake.intake(SPDX, '9.4')
checks += [
    ('a complete SPDX SBOM is accepted and converted', not wrong and out['bomFormat'] == 'CycloneDX' and out['components'][0]['purl'] == 'pkg:pypi/c@3.1'),
    ('the conversion keeps the graph and the hash', {'ref': 'SPDXRef-splunk', 'dependsOn': ['SPDXRef-c']} in out['dependencies']
     and out['components'][0]['hashes'][0]['alg'] == 'SHA-256'),
    ('intake rejects SPDX with undeclared dependencies', bool(sbom_intake.intake(broken(SPDX, lambda d: d['relationships'].pop()), '9.4')[1])),
    ('intake rejects a file that is neither format', bool(sbom_intake.intake({'hello': 1}, '1')[1])),
    ('a recorded product is named for its intake record', sbom_intake.project_name('confluence') == 'Confluence'),
]

REG = yaml.safe_load(open(os.path.join(HERE, 'sboms.yaml'), encoding='utf-8'))
FIND = [{'component': {'uuid': 'c1', 'project': 'p1', 'purl': 'pkg:maven/org.a/a@1.0'}, 'vulnerability': {'uuid': 'v1', 'vulnId': 'CVE-2099-0001'}},
        {'component': {'uuid': 'c2', 'project': 'p1', 'purl': 'pkg:maven/org.b/b@2.0'}, 'vulnerability': {'uuid': 'v2', 'vulnId': 'CVE-2099-0002'}}]


def stmt(vid, purl, state='not_affected', just='code_not_reachable', detail='The vulnerable class is never loaded.'):
    a = {'state': state, 'detail': detail}
    if just:
        a['justification'] = just
    return {'id': vid, 'analysis': a, 'affects': [{'ref': f'urn:cdx:x/1#{purl}'}]}


VEX = {'serialNumber': 'urn:uuid:vex-1', 'metadata': {'timestamp': '2099-01-01T00:00:00Z', 'component': {'version': '10.3'}},
       'vulnerabilities': [stmt('CVE-2099-0001', 'pkg:maven/org.a/a@1.0'),
                           stmt('CVE-2099-0002', 'pkg:maven/org.b/b@2.0', state='exploitable', just=None),
                           stmt('CVE-2099-0003', 'pkg:maven/org.b/b@2.0'),
                           stmt('CVE-2099-0002', 'pkg:maven/org.b/b@2.0', just='it is fine')]}
apply, refused = vex_intake.decide(VEX, 'jira', FIND, REG, 'Atlassian')
checks += [
    ('one sound statement is applied as a suppression', len(apply) == 1 and apply[0]['isSuppressed'] is True and apply[0]['analysisState'] == 'NOT_AFFECTED'
     and apply[0]['analysisJustification'] == 'CODE_NOT_REACHABLE' and apply[0]['vulnerability'] == 'v1'),
    ('the suppression names the supplier and its document', 'Atlassian' in apply[0]['analysisDetails'] and 'urn:uuid:vex-1' in apply[0]['analysisDetails']),
    ('exploitable, unmatched, and unjustified statements are refused', len(refused) == 3),
]
other = dict(VEX, metadata={'component': {'version': '10.2'}})
checks.append(('a statement about an unfielded version is refused', vex_intake.decide(other, 'jira', FIND, REG, 'Atlassian')[0] == []))
checks.append(('a product without an accepted SBOM takes no statements', vex_intake.decide(VEX, 'nios', FIND, REG, 'Infoblox')[0] == []))

T = [{'key': 'VULN-901', 'source': 'dependency-track', 'application': 'jira', 'cve': 'CVE-2099-0001', 'tier': '14-day', 'status': 'Open'},
     {'key': 'VULN-902', 'source': 'dependency-track', 'application': 'jira', 'cve': 'CVE-2099-0002', 'tier': '60-day', 'status': 'Open'},
     {'key': 'VULN-903', 'source': 'dependency-track', 'application': 'analyst-assistant', 'cve': 'CVE-2099-0003', 'tier': '3-day', 'status': 'Open'},
     {'key': 'VULN-904', 'source': 'dependency-track', 'application': 'Confluence', 'cve': 'CVE-2099-0004', 'tier': '3-day', 'status': 'Open'}]
need = supplier_actions.needed(T, REG)
checks += [
    ('a material vendor finding needs a supplier action', [a['ticket'] for a in need] == ['VULN-901', 'VULN-904']),
    ('an asked ticket is not asked again', supplier_actions.needed(T, dict(REG, supplier_actions=[{'ticket': 'VULN-901'}, {'ticket': 'VULN-904'}])) == []),
    ('a recorded product takes its intake record\'s VPMP tags', vendor_tags.tags('confluence').startswith('exposure-public')),
    ('an unrecorded product takes the highest weight', vendor_tags.tags('nios') == vendor_tags.UNRECORDED),
]

# The check, against broken copies.
FILES = ['tools/suppliers/check_sboms.py', 'tools/suppliers/sboms.yaml', 'tools/suppliers/suppliers.yaml', 'tools/contracts/contracts.yaml',
         'infra/inventory/applications.yaml', 'tools/clock.json', 'infra/kubernetes/dependency-track/settings.yaml',
         'infra/pipeline/templates/vendor-sbom.gitlab-ci.yml', 'tools/github/wiki/Application-Security-Plan.md',
         'tools/github/wiki/Supply-Chain-Risk-Management-Plan.md']
R = 'tools/suppliers/sboms.yaml'


def run(edits):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        for f, old, new in edits:
            p = os.path.join(d, f)
            t = open(p, encoding='utf-8').read()
            assert t.count(old) >= 1, f'the case no longer matches {f}: {old!r}'
            open(p, 'w', encoding='utf-8').write(t.replace(old, new))
        return subprocess.run([sys.executable, os.path.join(d, FILES[0]), d], capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


good = run([])
checks.append(('the check accepts the repository', good.returncode == 0))
if good.returncode:
    print(good.stdout)
CASES = {
    'a software contract with no product': [(R, '  blancco:\n    supplier: blancco\n    contract: C30\n', '  blancco:\n    supplier: blancco\n    contract: C99\n')],
    'a fielded product missing': [(R, '  gitlab: { supplier: gitlab, contract: C04, status: sbom, intake: SBI-0003 }\n', '')],
    'an SBOM for a version not fielded': [(R, "{ id: SBI-0002, product: jira, version: '10.3'", "{ id: SBI-0002, product: jira, version: '10.2'")],
    'a product covered by a rejected SBOM': [(R, 'keyfactor: { supplier: keyfactor, contract: C11, status: sbom, intake: SBI-0008 }',
                                              'keyfactor: { supplier: keyfactor, contract: C11, status: sbom, intake: SBI-0007 }')],
    'a gap with no finding': [(R, '    finding: SCRM-11\n', '    finding: SCRM-99\n')],
    'an overdue request': [(R, '    product: Blancco Drive Eraser\n    status: requested\n    due: 2029-03-31', '    product: Blancco Drive Eraser\n    status: requested\n    due: 2000-01-31')],
    'a rejection without reasons': [(R, '    result: rejected\n    reasons: [The dependency graph', '    result: rejected\n    notes: [The dependency graph')],
    'a format the criteria do not accept': [(R, 'format: CycloneDX 1.4, received: DATE-PENDING, result: accepted, components: 241', 'format: CycloneDX 1.2, received: DATE-PENDING, result: accepted, components: 241')],
    'a repeated intake ID': [(R, '{ id: SBI-0012, product: dependency-track', '{ id: SBI-0011, product: dependency-track')],
    'a supplier action on a non-material tier': [(R, 'supplier_actions: []', 'supplier_actions:\n  - { id: SA-0001, product: jira, ticket: VULN-1, tier: 60-day }')],
    'an intake account that may manage the portfolio': [('infra/kubernetes/dependency-track/settings.yaml',
                                                          'permissions: [BOM_UPLOAD, PROJECT_CREATION_UPLOAD, VIEW_PORTFOLIO, VIEW_VULNERABILITY, VULNERABILITY_ANALYSIS]\n  binding:\n    subject: "project_path:program-office',
                                                          'permissions: [BOM_UPLOAD, PORTFOLIO_MANAGEMENT]\n  binding:\n    subject: "project_path:program-office')],
    'vendor projects not tagged fielded': [('infra/pipeline/templates/vendor-sbom.gitlab-ci.yml', 'projectTags=$TAGS,fielded,vendor', 'projectTags=$TAGS,vendor')],
    'the template skipping VEX intake': [('infra/pipeline/templates/vendor-sbom.gitlab-ci.yml', 'tools/suppliers/vex_intake.py', 'tools/suppliers/vex.py')],
    'the SCRM Plan not naming the register': [('tools/github/wiki/Supply-Chain-Risk-Management-Plan.md', 'tools/suppliers/sboms.yaml', 'the register')],
}
for name, edits in CASES.items():
    r = run(edits)
    checks.append((f'refuses {name}', r.returncode != 0))

failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(f"{'ok' if ok else 'FAILED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(checks)} checks of vendor SBOM intake, VEX intake, supplier actions, and the register check hold')
