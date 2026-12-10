"""Test check_libraries.py: the real libraries pass, and each broken copy fails for its own reason."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIB = 'threat-models/models/central-security-repo/libraries'
COPY = [LIB, 'infra/landing-zone', 'infra/network', 'docs/01-system-description.md', 'tools/threat-models']
SKIP = shutil.ignore_patterns('.terraform', '*.tfstate*', '__pycache__')


def build(root):
    for rel in COPY:
        src, dst = os.path.join(ROOT, rel), os.path.join(root, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=SKIP)
        else:
            shutil.copy(src, dst)


def run(root):
    p = subprocess.run([sys.executable, os.path.join(root, 'tools', 'threat-models', 'check_libraries.py'), '--root', root],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


TECH = f'{LIB}/05-tech-assets-lib'
CASES = {
    'a generated file edited by hand': (f'{LIB}/06-boundaries-lib/02-cloud-networks.yml', 'Hub Trust Subnet', 'Hub Inside Subnet', 'generated libraries'),
    'a namespace the code no longer has': ('infra/network/flows.yaml', '      - name: confluence\n', '      - name: wiki\n', 'generated libraries'),
    'a technology Threagile does not know': (f'{TECH}/04-platform-applications.yml', 'technology: sourcecode-repository', 'technology: git-server', "technology 'git-server'"),
    'a confidentiality off the scale': (f'{LIB}/04-data-assets-lib/03-software-supply-chain.yml', 'confidentiality: public', 'confidentiality: secret', "confidentiality 'secret'"),
    'a boundary type Threagile does not know': (f'{LIB}/06-boundaries-lib/01-perimeters.yml', 'type: network-cloud-security-group', 'type: network-paas', "type 'network-paas'"),
    'a tag outside the tag library': (f'{TECH}/04-platform-applications.yml', '      - feature:saml-sp', '      - feature:sso', 'tag feature:sso'),
    'a duplicate technical asset id': (f'{TECH}/08-alternate-site.yml', 'id: standby-dns', 'id: data-center-dns', 'id data-center-dns is also used'),
    'a component with no asset': (f'{TECH}/04-platform-applications.yml', '  # component: Documentation platform\n', '', 'component Documentation platform: no technical asset'),
    'a trace to a renamed component': ('docs/01-system-description.md', '| Documentation platform |', '| Wiki platform |', 'traces to component Documentation platform'),
    'a managed service with no asset': (f'{TECH}/03-cloud-platform-services.yml', '  # service: confluence-database\n', '', 'service confluence-database: no technical asset'),
    'a trace to a service that is gone': (f'{TECH}/03-cloud-platform-services.yml', '  # service: security-export', '  # service: security-archive', 'traces to service security-archive'),
    'a title shared by two kinds': (f'{LIB}/04-data-assets-lib/07-business-content.yml', '  Tickets and Change Records:', '  Confluence:', 'both a technical asset and a data asset'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, 'ok')
    build(root)
    code, out = run(root)
    if code != 0:
        failed.append('the real libraries: ' + out)
    for name, (rel, old, new, expect) in CASES.items():
        root = os.path.join(tmp, name.replace(' ', '-'))
        build(root)
        p = os.path.join(root, rel)
        text = open(p, encoding='utf-8').read()
        if text.count(old) != 1:
            failed.append(f'{name}: the case no longer matches its file ({text.count(old)} matches)')
            continue
        open(p, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new))
        code, out = run(root)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')

if failed:
    sys.exit('\n'.join(failed))
print(f'The real libraries pass, and {len(CASES)} broken copies are rejected')
