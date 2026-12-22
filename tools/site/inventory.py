"""Build the site's application and model inventory page. AP-4.7.1 and DI-1.1.1.

Reads infra/inventory/applications.yaml, which stands in for the Application and Model
object types in Jira Service Management Assets, and lists first-party and third-party
records side by side with the same fields. Each record links to its intake record, its
AI use cases, the AI Component Catalog entries it relies on, and its threat model from
threat-models/register.yaml. Run it after threat_models.py, so a published report is
linked directly.

Usage: python tools/site/inventory.py <out.html>
"""
import html
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]
SITE = os.path.dirname(os.path.dirname(os.path.abspath(OUT)))
REPO_URL = 'https://github.com/jessestarkey/Kestrel'
CATALOG_URL = REPO_URL + '/wiki/AI-Component-Catalog'

inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
reg = yaml.safe_load(open(os.path.join(ROOT, 'threat-models', 'register.yaml'), encoding='utf-8'))
cat = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'catalog.yaml'), encoding='utf-8'))
tm = {e['intake']: e for e in reg['models']}
e = html.escape


def threat_model(rec):
    t = tm.get(rec.get('intake'))
    prefix = ''
    if not t and rec.get('use_cases'):
        # A model is modeled with the application that serves its use case.
        app = next((a for a in inv['applications'].values() if a.get('ai_use_case') in rec['use_cases']), {})
        t = tm.get(app.get('intake'))
        prefix = f'With {e(app.get("name", ""))}: ' if t else ''
    if not t:
        return 'No intake record', 'none'
    if t.get('status') == 'modeled':
        app = os.path.basename(t['model'])
        report = os.path.join(SITE, 'threat-models', app, 'report.html')
        href = f'../threat-models/{app}/report.html' if os.path.isfile(report) else '../threat-models/'
        return f'{prefix}<a href="{href}">{e(t["id"])}</a>, modeled', 'modeled'
    return f'{prefix}<a href="../threat-models/">{e(t["id"])}</a>, due {e(str(t.get("due")))}', 'pending'


def row(key, rec, kind):
    use = rec.get('use_cases') or ([rec['ai_use_case']] if rec.get('ai_use_case') else [])
    links = []
    if rec.get('intake'):
        links.append(f'<a href="{REPO_URL}/blob/main/infra/jira/records/{e(rec["intake"])}">Intake</a>')
    # Catalog entries name the models they feed, never the applications built on them.
    entries = [c['id'] for c in cat['entries'] if key in c.get('used_by', [])] if kind == 'model' else []
    if entries:
        links.append(f'<a href="{CATALOG_URL}">Catalog</a>: ' + ', '.join(e(x) for x in entries))
    tmtext, tmstate = threat_model(rec)
    host = rec.get('host') or rec.get('system', '')
    addons = rec.get('add_ons') or []
    addon_html = (f'<details><summary class="note">{len(addons)} add-on{"s" if len(addons) != 1 else ""}</summary><ul class="note">'
                  + ''.join(f'<li>{e(a["product"])}, version {e(str(a["version"]))}</li>' for a in addons) + '</ul></details>') if addons else ''
    attrs = {'kind': kind, 'origin': rec['origin'], 'lifecycle': rec['lifecycle'], 'owner': rec['owner'],
             'criticality': rec['mission_criticality'], 'classification': rec['classification'], 'tm': tmstate}
    data = ' '.join(f'data-{k}="{e(str(v))}"' for k, v in attrs.items())
    return (f'<tr {data}><td class="key">{e(rec["assets"])}</td><td><strong>{e(rec["name"])}</strong><br><span class="note">{e(host)}</span>{addon_html}</td>'
            f'<td>{kind.title()}<br><span class="note">{e(rec["origin"])}</span></td><td>{e(rec["lifecycle"])}</td>'
            f'<td>{e(rec["owner"])}<br><span class="note">{e(rec.get("product_owner", ""))}</span></td>'
            f'<td>{e(rec["mission_criticality"])}</td><td>{e(rec["classification"])}</td>'
            f'<td class="key">{"<br>".join(e(u) for u in use) or "None"}</td><td>{tmtext}</td><td>{" &middot; ".join(links)}</td></tr>')


rows = [row(k, v, 'application') for k, v in inv['applications'].items()]
rows += [row(k, v, 'model') for k, v in inv['models'].items()]
pending = ''.join(f'<li><strong>{e(k)}</strong>: {e(v)}. <a href="{CATALOG_URL}">Catalog</a>: '
                  + (', '.join(e(c['id']) for c in cat['entries'] if k in c.get('used_by', [])) or 'none') + '</li>'
                  for k, v in inv.get('vendor_models', {}).items())
recs = list(inv['applications'].values()) + list(inv['models'].values())


def select(field, label):
    vals = sorted({str(r[field]) for r in recs}) if field in recs[0] else []
    if field == 'kind':
        vals = ['application', 'model']
    if field == 'tm':
        vals = ['modeled', 'pending', 'none']
    opts = ''.join(f'<option value="{e(v)}">{e(v)}</option>' for v in vals)
    return f'<label>{label} <select data-filter="{field}"><option value="">All</option>{opts}</select></label>'


filters = ' '.join([select('kind', 'Kind'), select('origin', 'Origin'), select('lifecycle', 'Lifecycle'),
                    select('owner', 'Owner'), select('mission_criticality', 'Mission criticality').replace('data-filter="mission_criticality"', 'data-filter="criticality"'),
                    select('classification', 'Classification'), select('tm', 'Threat model')])

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KESTREL application and model inventory</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; margin: 0; color: #1d2433; background: #fbf8f2; }}
header {{ background: #14213d; color: #fff8ec; padding: 24px 16px; }}
header a {{ color: #f2c14e; }}
main {{ max-width: 1300px; margin: 0 auto; padding: 16px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #d9d2c3; vertical-align: top; }}
.note {{ color: #5a6170; font-size: 13px; }}
.key {{ white-space: nowrap; }}
details ul {{ margin: 4px 0 0 0; padding-left: 18px; }}
summary {{ cursor: pointer; }}
.filters {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0; }}
select {{ font: inherit; padding: 2px 4px; }}
@media (prefers-color-scheme: dark) {{
  body {{ color: #e8e4da; background: #11151e; }}
  th, td {{ border-color: #2c3342; }}
  .note {{ color: #a7adb8; }}
  a {{ color: #f2c14e; }}
}}
</style>
</head>
<body>
<header>
<p><a href="../">KESTREL program documents</a></p>
<h1>Application and model inventory</h1>
<p>Every application and model KESTREL builds or adopts, first-party and third-party side by side, as the Assets inventory holds them.</p>
</header>
<main>
<p class="note">Notional system. KESTREL is fictional. This page is generated from <a href="{REPO_URL}/blob/main/infra/inventory/applications.yaml">applications.yaml</a>, which stands in for the Assets export.</p>
<div class="filters">{filters}</div>
<p class="note" id="count"></p>
<table>
<thead><tr><th>Assets key</th><th>Name and host</th><th>Kind</th><th>Lifecycle</th><th>Owner</th><th>Mission criticality</th><th>Classification</th><th>AI use cases</th><th>Threat model</th><th>Records</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
<h2>Pending vendor model records</h2>
<p class="note">Vendor-hosted models get a record once GV-4.6.3 completes their supplier review. The table above lists those registered.</p>
<ul>{pending or '<li>None waiting.</li>'}</ul>
</main>
<script>
const rows = [...document.querySelectorAll('tbody tr')];
const sels = [...document.querySelectorAll('select[data-filter]')];
function apply() {{
  let shown = 0;
  for (const r of rows) {{
    const ok = sels.every(s => !s.value || r.dataset[s.dataset.filter] === s.value);
    r.hidden = !ok;
    if (ok) shown++;
  }}
  document.getElementById('count').textContent = shown + ' of ' + rows.length + ' records';
}}
sels.forEach(s => s.addEventListener('change', apply));
apply();
</script>
</body>
</html>
"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
print(f'Inventory page: {len(inv["applications"])} applications, {len(inv["models"])} models')
