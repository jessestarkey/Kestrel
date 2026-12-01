"""Build the outcome dependency graph page from the Security Implementation Plan.

Reads docs/04-sip/dependencies.json, which tools/sip/build.py writes, and the page
template tools/sip/graph.html. Writes <out>/index.html, a single self-contained page
with the data embedded. The Pages workflow publishes it.

Run from the repository root: python tools/sip/graph.py _site
"""
import datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site')
data = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
# Date the page by the last commit that changed the plan's data, not by the build.
try:
    when = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', 'docs/04-sip/dependencies.json'],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
except (OSError, subprocess.CalledProcessError):
    when = ''
data['generated'] = when or datetime.date.today().isoformat()
blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
page = open(os.path.join(ROOT, 'tools', 'sip', 'graph.html'), encoding='utf-8').read()
assert page.count('/*__DATA__*/null') == 1
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page.replace('/*__DATA__*/null', blob))
print(f"{os.path.join(out, 'index.html')}: {len(data['outcomes'])} outcomes")
