"""Name the supplier actions a vendor product's findings need. AP-2.12.2, under ASP Section 3.

Dependency-Track correlates every accepted vendor SBOM each day, and each new
vulnerability opens a VULN ticket that the VPMP tiering job places in its tier. That
ticket is the program's risk process, and it stays on KESTREL's clock whatever the
supplier says. A material exposure also needs the supplier: a fix date or an
exploitability statement. Material means a tier of 14 days or less.

This reads the open VULN tickets, in the form infra/findings/collect.py writes them, and
lists each material ticket on a vendor product that has no supplier action yet in
tools/suppliers/sboms.yaml. The supply chain lead sends each request and records it.

Usage: python supplier_actions.py TICKETS.json
Prints one line per action to open. Exits 0 whatever it finds.
"""
import json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sbom_intake

MATERIAL = {'3-day-triage', '3-day', '14-day'}


def needed(tickets, register):
    """Each (ticket, product, supplier) still needing a supplier action."""
    vendor = {}
    for group in ('products', 'pending_records'):
        for k, p in (register.get(group) or {}).items():
            if p.get('status') == 'sbom':
                # A ticket names the inventory key once collect.py maps it, or the project.
                vendor[k] = vendor[sbom_intake.project_name(k, register)] = (k, p['supplier'])
    asked = {a.get('ticket') for a in register.get('supplier_actions') or []}
    out = []
    for t in tickets:
        hit = vendor.get(t.get('application')) or vendor.get(t.get('project'))
        if t.get('source') == 'dependency-track' and t.get('status') != 'Done' and hit and t.get('tier') in MATERIAL and t['key'] not in asked:
            out.append({'ticket': t['key'], 'product': hit[0], 'supplier': hit[1], 'vulnerability': t.get('cve'), 'tier': t['tier']})
    return out


if __name__ == '__main__':
    reg = yaml.safe_load(open(os.path.join(HERE, 'sboms.yaml'), encoding='utf-8'))
    for a in needed(json.load(open(sys.argv[1], encoding='utf-8')), reg):
        print(f"{a['ticket']}: ask {a['supplier']} for a fix date or a VEX statement on {a['vulnerability']} in {a['product']} ({a['tier']})")
