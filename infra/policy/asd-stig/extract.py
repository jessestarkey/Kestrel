"""Extract the ASD STIG's rules from DISA's release into asd-v6r5.json. AP-3.3.1.

DISA publishes the Application Security and Development STIG only as a manual XCCDF
benchmark, with no SCAP content. This script reads the benchmark inside DISA's zip and
writes each rule's group ID, rule ID, STIG ID, severity, title, and CCIs, which the
mapping, its check, and the compliance scan all read. The zip's SHA-256 is recorded, so
the extract can be traced to the exact file DISA published.

Usage, from the repository root:
    python infra/policy/asd-stig/extract.py U_ASD_V6R5_STIG.zip
The zip comes through Artifactory's mirror of DISA's download site in the real system.
"""
import hashlib, json, os, re, sys, zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
X = {'x': 'http://checklists.nist.gov/xccdf/1.1'}
CAT = {'high': 'CAT I', 'medium': 'CAT II', 'low': 'CAT III'}


def extract(zip_path):
    data = open(zip_path, 'rb').read()
    with zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.endswith('-xccdf.xml'))
        root = ET.fromstring(z.read(name))
    release = next(p.text for p in root.findall('x:plain-text', X) if p.get('id') == 'release-info')
    out = {
        'stig': root.find('x:title', X).text,
        'version': root.find('x:version', X).text,
        'release': re.search(r'Release: (\d+)', release)[1],
        'benchmark_date': re.search(r'Benchmark Date: (.+)$', release)[1].strip(),
        'source': {'file': os.path.basename(zip_path), 'sha256': hashlib.sha256(data).hexdigest(), 'benchmark': os.path.basename(name)},
        'rules': [],
    }
    for g in root.findall('x:Group', X):
        r = g.find('x:Rule', X)
        out['rules'].append({
            'vid': g.get('id'), 'rule_id': r.get('id'), 'stig_id': r.find('x:version', X).text,
            'severity': r.get('severity'), 'severity_cat': CAT[r.get('severity')], 'title': r.find('x:title', X).text.strip(),
            'ccis': [i.text for i in r.findall('x:ident', X) if 'cci' in (i.get('system') or '').lower()],
        })
    return out


if __name__ == '__main__':
    out = extract(sys.argv[1])
    path = os.path.join(HERE, f"asd-v{out['version']}r{out['release']}.json")
    json.dump(out, open(path, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    print(f"{out['stig']} V{out['version']}R{out['release']}: {len(out['rules'])} rules written to {os.path.basename(path)}")
