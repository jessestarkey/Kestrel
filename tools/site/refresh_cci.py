"""Derive tools/site/data/cci.json from DISA's CCI list.

The checklist pages show the NIST SP 800-53 Rev 5 control behind each CCI a STIG rule
cites. DISA publishes the mapping as U_CCI_List.zip on its public STIG download site.
Rerun this when DISA publishes a new list:

    python tools/site/refresh_cci.py U_CCI_List.zip
"""
import json, os, sys, zipfile
import xml.etree.ElementTree as ET

NS = '{http://iase.disa.mil/cci}'
z = zipfile.ZipFile(sys.argv[1])
root = ET.fromstring(z.read(next(n for n in z.namelist() if n.lower().endswith('.xml'))))
out = {'source': f"DISA CCI List, version {root.findtext(NS + 'metadata/' + NS + 'version')}", 'cci': {}}
for item in root.iter(NS + 'cci_item'):
    rev5 = [r.get('index') for r in item.iter(NS + 'reference')
            if r.get('title') == 'NIST SP 800-53 Revision 5']
    out['cci'][item.get('id')] = [rev5[0] if rev5 else '', item.findtext(NS + 'definition') or '']
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'cci.json')
json.dump(out, open(path, 'w', encoding='utf-8', newline='\n'), separators=(',', ':'))
print(f"{len(out['cci'])} CCIs from {out['source']}")
