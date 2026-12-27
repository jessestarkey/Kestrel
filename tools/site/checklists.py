"""Build the STIG checklist viewer from the CKLB files filed as evidence.

Every *.cklb under evidence/ is a DISA checklist, exported from STIG Manager. This
script keeps each rule's identifiers, severity, status, finding details, and the
check, fix, and discussion text, maps each CCI to its NIST SP 800-53 Rev 5 control
from tools/site/data/cci.json, and embeds it all in tools/site/checklists.html.

Run from the repository root: python tools/site/checklists.py <out.html>
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]
cci = json.load(open(os.path.join(ROOT, 'tools', 'site', 'data', 'cci.json'), encoding='utf-8'))
KEEP = ['group_id', 'rule_id', 'rule_version', 'rule_title', 'severity', 'status', 'finding_details',
        'comments', 'check_content', 'fix_text', 'discussion', 'ccis']

checklists, used = [], set()
for path in sorted(glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', '*.cklb'))):
    d = json.load(open(path, encoding='utf-8'))
    for s in d['stigs']:
        rules = [{k: r.get(k) for k in KEEP} for r in s['rules']]
        for r in rules:
            used.update(r['ccis'] or [])
        checklists.append({
            'id': f"{d['target_data'].get('host_name')}-{s['stig_id']}",
            'asset': d['target_data'].get('host_name'), 'fqdn': d['target_data'].get('fqdn'),
            'stig': s['stig_name'], 'stigId': s['stig_id'], 'version': s.get('version'), 'release': s.get('release_info'),
            'activity': os.path.basename(os.path.dirname(path)),
            'record': os.path.relpath(os.path.join(os.path.dirname(path), 'README.md'), ROOT).replace(os.sep, '/'),
            'file': os.path.relpath(path, ROOT).replace(os.sep, '/'), 'rules': rules})

data = {'checklists': checklists, 'cciSource': cci['source'],
        'cci': {c: cci['cci'].get(c, ['', '']) for c in sorted(used)}}
blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
page = open(os.path.join(ROOT, 'tools', 'site', 'checklists.html'), encoding='utf-8').read()
assert page.count('/*__DATA__*/null') == 1
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(page.replace('/*__DATA__*/null', blob))
print(f'{len(checklists)} checklists, {sum(len(c["rules"]) for c in checklists)} rules')
