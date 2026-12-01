"""Build KESTREL's GitHub Pages site: a homepage and the dependency graph.

The homepage links to the core documents in the repository, the governing documents
in the wiki, and the tools. It reads each document's title and version from the
document itself, and lists every wiki page source in tools/github/wiki, so a new plan
appears without editing this script. The dependency graph is built by
tools/sip/graph.py into dependencies/.

Run from the repository root: python tools/site/build.py _site
"""
import html, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_site'))
REPO_URL = 'https://github.com/jessestarkey/Kestrel'
WIKI_URL = REPO_URL + '/wiki'
BOARD_URL = 'https://github.com/users/jessestarkey/projects/3'
WIKI_SRC = os.path.join(ROOT, 'tools', 'github', 'wiki')

# Core documents, in the order the RMF produces them.
CORE = [
    ('docs/01-system-description.md', 'What KESTREL is, its components, users, data flows, and interconnections.'),
    ('docs/02-ccsd.md', 'Information types, categorization, baseline, overlays, and tailoring. RMF Step 2.'),
    ('docs/03-sadd/index.md', 'The security architecture, outcome by outcome, translated from the approved controls.'),
    ('docs/04-sip/index.md', 'The products, teams, phases, and dates that build each outcome. RMF Step 3.'),
    ('docs/05-sctm/index.md', 'Every control in the selection, with its designation, status, and implementation narrative.'),
    ('docs/06-ssp/index.md', 'How security works in KESTREL, told capability by capability.'),
]

# One line per governing document. A page missing here falls back to its first sentence.
DESC = {
    'Account-Management-Plan': 'Identity assurance, authentication, sessions, account lifecycle, access reviews, and privileged, emergency, and vendor access.',
    'Configuration-Management-Plan': 'Baselines, change control, hardening, permitted services, network access control, and maintenance.',
    'Vulnerability-and-Patch-Management-Plan': 'Remediation deadlines, patch windows, and how unpatchable assets are protected.',
    'Application-Security-Plan': 'Coding standards, pipeline gates, release risk thresholds, and runtime protection.',
    'AI-ML-Security-Plan': 'Assurance levels, AI test thresholds, model serving rules, and agent memory.',
    'Data-Management-Plan': 'Classification, retention and disposition, minimization, and data handling.',
    'Key-Management-Plan': 'Approved cryptography, key tiers, rotation, escrow, and the CNSA 2.0 transition.',
    'Incident-Response-Plan': 'Declaring, containing, reporting, and closing out incidents, including AI and fleet incidents.',
    'Contingency-Plan': 'Recovery objectives, backups, the alternate site, and flying without the cloud.',
    'Supply-Chain-Risk-Management-Plan': 'Supplier assessment and tiering, the contract clause library, and hardware provenance.',
    'Continuous-Monitoring-Plan': 'What is checked, how often, and how status reaches the AO.',
    'Compliance-Program-Plan': 'Binding requirements, automated compliance checks, evidence, assessments, and audits.',
    'Governance-Program-Charter': 'The security policy, roles, steering committee, Configuration Control Board, and exceptions.',
    'Risk-Management-Program-Charter': 'The risk method, appetite, acceptance authority, register, and threat intelligence.',
    'AI-ML-Governance-Charter': 'The AI use case inventory, review board, responsible AI policy, and AI supplier risk.',
    'Privacy-Program-Charter-and-Policy': 'What personal information KESTREL holds, who answers for it, and how it is corrected.',
    'SIA-2026-0001-Coding-Agent-Memory': 'Security impact analysis of persistent memory for the coding agent.',
    'Break-Glass-Account-Retrieval': 'Restoring administrative access when the normal identity path has failed.',
}
GROUPS = [('Plans', lambda n: n.endswith('-Plan')),
          ('Charters and policy', lambda n: 'Charter' in n),
          ('Records', lambda n: n.startswith('SIA-')),
          ('Runbooks', lambda n: True)]


def read(path):
    return open(path, encoding='utf-8').read()


def title(text):
    m = re.search(r'^# (.+)$', text, re.M)
    return m.group(1).strip() if m else ''


def version(text):
    m = re.search(r'^\| [A-Za-z/ ()]*Version \| ([0-9][0-9.]*)', text, re.M)
    return m.group(1) if m else ''


def first_sentence(text):
    for para in text.split('\n\n'):
        p = para.strip()
        if p and not p.startswith(('#', '>', '|', '*', '-', '<')):
            return re.split(r'(?<=\.)\s', p, 1)[0]
    return ''


def short(t):
    return re.sub(r'^KESTREL ', '', t)


def card(href, name, ver, desc, ext=False):
    v = f'<span class="ver">v{html.escape(ver)}</span>' if ver else ''
    return (f'<li><a href="{html.escape(href)}"><span class="name">{html.escape(name)}</span>{v}</a>'
            f'<p>{html.escape(desc)}</p></li>')


core = []
for path, desc in CORE:
    text = read(os.path.join(ROOT, path))
    core.append(card(f'{REPO_URL}/blob/main/{path}', short(title(text)), version(text), desc))

pages = sorted(f[:-3] for f in os.listdir(WIKI_SRC) if f.endswith('.md') and f not in ('Home.md', '_Sidebar.md'))
groups = {g: [] for g, _ in GROUPS}
for name in pages:
    text = read(os.path.join(WIKI_SRC, name + '.md'))
    g = next(g for g, test in GROUPS if test(name))
    groups[g].append(card(f'{WIKI_URL}/{name}', short(title(text)) or name.replace('-', ' '), version(text),
                          DESC.get(name) or first_sentence(text)))

tools = [card('dependencies/', 'Outcome Dependency Graph', '', 'Every outcome as a node, with arrows to the outcomes that wait on it.'),
         card(BOARD_URL, 'Project Board', '', 'The work items, standing in for Jira, with each one\'s phase, team, and status.'),
         card(WIKI_URL, 'Program Wiki', '', 'The program space, standing in for Confluence, where the governing documents live.'),
         card(REPO_URL, 'Repository', '', 'The configuration-controlled documents, and the sources and build scripts behind them.')]

try:
    when = subprocess.run(['git', 'log', '-1', '--format=%cs'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
except (OSError, subprocess.CalledProcessError):
    when = ''

sections = [('Core documents', 'The authorization documents, in the order the RMF produces them.', core)]
sections += [(g, '', groups[g]) for g, _ in GROUPS if groups[g]]
sections.append(('Tools', '', tools))
body = '\n'.join(
    f'<section><h2>{html.escape(h)}</h2>' + (f'<p class="lede">{html.escape(l)}</p>' if l else '') +
    f'<ul class="cards">{"".join(items)}</ul></section>' for h, l, items in sections)

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KESTREL Program Documents</title>
<link rel="icon" href="kestrel-mark.svg">
<style>
:root {{
  color-scheme: light;
  --surface-0: #f4f3f0; --surface-1: #fcfcfb; --border: #dddcd6;
  --text-primary: #0b0b0b; --text-secondary: #52514e; --text-muted: #77766f;
  --accent: #2a78d6; --focus: #0b0b0b;
}}
@media (prefers-color-scheme: dark) {{
  :root:where(:not([data-theme="light"])) {{
    color-scheme: dark;
    --surface-0: #121211; --surface-1: #1a1a19; --border: #3a3a37;
    --text-primary: #f0efec; --text-secondary: #c3c2b7; --text-muted: #9a998f;
    --accent: #3987e5; --focus: #f0efec;
  }}
}}
:root[data-theme="dark"] {{
  color-scheme: dark;
  --surface-0: #121211; --surface-1: #1a1a19; --border: #3a3a37;
  --text-primary: #f0efec; --text-secondary: #c3c2b7; --text-muted: #9a998f;
  --accent: #3987e5; --focus: #f0efec;
}}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; }}
body {{ background: var(--surface-0); color: var(--text-primary); font: 15px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
main {{ max-width: 1100px; margin: 0 auto; padding: 32px 24px 48px; }}
header {{ display: flex; gap: 18px; align-items: center; margin-bottom: 8px; }}
header img {{ width: 64px; height: 64px; flex: none; }}
h1 {{ font-size: 26px; margin: 0; font-weight: 650; }}
.intro {{ color: var(--text-secondary); max-width: 75ch; margin: 12px 0 8px; }}
.notional {{ color: var(--text-muted); font-size: 13px; margin: 0 0 24px; }}
section {{ margin-top: 28px; }}
h2 {{ font-size: 17px; margin: 0 0 4px; }}
.lede {{ color: var(--text-secondary); margin: 0 0 10px; font-size: 14px; }}
.cards {{ list-style: none; padding: 0; margin: 10px 0 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 10px; }}
.cards li {{ background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }}
.cards a {{ color: var(--text-primary); text-decoration: none; display: flex; justify-content: space-between; gap: 10px; align-items: baseline; }}
.cards a:hover .name {{ text-decoration: underline; text-underline-offset: 3px; }}
.cards a:focus-visible {{ outline: 2px solid var(--focus); outline-offset: 3px; border-radius: 4px; }}
.name {{ font-weight: 600; color: var(--accent); }}
.ver {{ color: var(--text-muted); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.cards p {{ margin: 4px 0 0; color: var(--text-secondary); font-size: 13px; }}
footer {{ margin-top: 36px; color: var(--text-muted); font-size: 12px; }}
@media (max-width: 600px) {{
  main {{ padding: 24px 16px 40px; }}
  .cards {{ grid-template-columns: minmax(0, 1fr); }}
  header img {{ width: 48px; height: 48px; }}
  h1 {{ font-size: 22px; }}
}}
</style>
</head>
<body>
<main>
<header><img src="kestrel-mark.svg" alt=""><h1>KESTREL Program Documents</h1></header>
<p class="intro">KESTREL is a notional unmanned aircraft ISR system, built to show a PMO ISSE applying the SABER from categorization through the System Security Plan. This page links to every document the program keeps. The core documents live in the repository, and the governing plans, charters, records, and runbooks live in the program wiki.</p>
<p class="notional">Notional system. KESTREL is fictional, and nothing here describes a real program, real data, or a real authorization.</p>
{body}
<footer>Built from the repository{f' on {when}' if when else ''}.</footer>
</main>
</body>
</html>
"""

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
shutil.copy(os.path.join(ROOT, 'docs', 'assets', 'kestrel-mark.svg'), OUT)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'sip', 'graph.py'), os.path.join(OUT, 'dependencies')], check=True)
print(f'{OUT}: homepage with {len(core)} core documents and {len(pages)} wiki pages')
