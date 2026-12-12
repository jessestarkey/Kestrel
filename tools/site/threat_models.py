"""Build the site's threat model pages. AP-1.4.4.

The page lists every entry in the threat model register with its rigor and gate decision.
For each modeled application, the Threat models workflow's report, data flow diagram, and
data asset diagram are copied under threat-models/<application>/, each with a banner
marking it notional. The Pages workflow downloads the workflow's output into a folder and
passes it here. Run locally without that folder, the page lists the register and links
to each model's YAML instead.

Usage: python tools/site/threat_models.py <out dir> [<reports dir>]
"""
import html
import os
import shutil
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]
REPORTS = sys.argv[2] if len(sys.argv) > 2 else None
REPO_URL = 'https://github.com/jessestarkey/Kestrel'
PUBLISH = ['report.html', 'data-flow-diagram.html', 'data-flow-diagram.svg', 'data-asset-diagram.html', 'data-asset-diagram.svg']
BANNER = ('<div style="background:#7a2e14;color:#fff8ec;font:600 14px system-ui,sans-serif;padding:10px 16px;text-align:center">'
          'Notional system. KESTREL is fictional, so this threat model is published as a demonstration. '
          'A real program keeps its threat models behind its own access controls. '
          '<a style="color:#fff8ec" href="../">All threat models</a></div>')

reg = yaml.safe_load(open(os.path.join(ROOT, 'threat-models', 'register.yaml'), encoding='utf-8'))
inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
by_intake = {r['intake']: r for r in inv['applications'].values() if r.get('intake')}
os.makedirs(OUT, exist_ok=True)
rows, published = [], 0
for e in reg['models']:
    app = os.path.basename(e.get('model', '')) if e.get('model') else ''
    links = ''
    if e.get('status') == 'modeled':
        src = os.path.join(REPORTS, f'{app}-threat-model') if REPORTS else None
        if src and os.path.isfile(os.path.join(src, 'report.html')):
            dest = os.path.join(OUT, app)
            os.makedirs(dest, exist_ok=True)
            for name in PUBLISH:
                p = os.path.join(src, name)
                if not os.path.isfile(p):
                    continue
                if name.endswith('.html'):
                    text = open(p, encoding='utf-8').read()
                    i = text.find('>', text.find('<body')) + 1 if '<body' in text else 0
                    open(os.path.join(dest, name), 'w', encoding='utf-8', newline='\n').write(text[:i] + BANNER + text[i:])
                else:
                    shutil.copy(p, dest)
            published += 1
            links = (f'<a href="{app}/report.html">Report</a> &middot; <a href="{app}/data-flow-diagram.html">Data flow diagram</a>'
                     f' &middot; <a href="{app}/data-asset-diagram.html">Data asset diagram</a>')
        else:
            links = f'<a href="{REPO_URL}/tree/main/threat-models/{html.escape(e["model"])}">Model YAML</a>'
        g = e.get('gate') or {}
        state = f'Gate {html.escape(str(g.get("decision")))} on {g.get("date")} by {html.escape(str(g.get("reviewer")))}'
        if g.get('open'):
            state += f', {len(g["open"])} High findings open'
    else:
        state = f'Model due {e.get("due")}'
    rec = by_intake.get(e.get('intake'), {})
    owner = (f'<a href="../inventory/">{html.escape(rec["assets"])}</a><br>{html.escape(rec["owner"])}, {html.escape(rec["mission_criticality"])}'
             if rec else 'Not in the inventory')
    rows.append(f'<tr><td>{html.escape(e["id"])}</td><td>{html.escape(e["application"])}</td><td>{owner}</td>'
                f'<td>{html.escape(e["rigor"])}</td><td>{state}</td><td>{links}</td></tr>')

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KESTREL threat models</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; margin: 0; color: #1d2433; background: #fbf8f2; }}
header {{ background: #14213d; color: #fff8ec; padding: 24px 16px; }}
header a {{ color: #f2c14e; }}
main {{ max-width: 1100px; margin: 0 auto; padding: 16px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #d9d2c3; vertical-align: top; }}
.note {{ color: #5a6170; }}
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
<h1>Threat models</h1>
<p>Every application and AI use case through intake, with the rigor its answers require and its design gate under ASP Section 2.</p>
</header>
<main>
<p class="note">Notional system. KESTREL is fictional, so its threat models are published as a demonstration. A real program keeps them behind its own access controls.</p>
<table>
<thead><tr><th>Model</th><th>Application</th><th>Inventory record</th><th>Rigor</th><th>Status</th><th>Published</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
<p class="note">Each report is the Threat models workflow's run on the Threagile image built from commit <code>{html.escape(str(reg["engine"]["commit"])[:12])}</code>.</p>
</main>
</body>
</html>
"""
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
print(f'Threat models page: {len(rows)} register entries, {published} reports published')
