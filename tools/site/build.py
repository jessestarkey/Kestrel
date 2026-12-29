"""Build KESTREL's GitHub Pages site: a homepage and the dependency graph.

The homepage opens with progress: the current phase's activities done against the demo
clock, and the latest evidence records.

The homepage links to the core documents in the repository, the governing documents
in the wiki, and the tools. It reads each document's title and version from the
document itself, and lists every wiki page source in tools/github/wiki, so a new plan
appears without editing this script. The dependency graph is built by
tools/sip/graph.py into dependencies/, and the landing zone console by
tools/site/landing_zone.py into landing-zone/, the inventory by
tools/site/inventory.py into inventory/, the asset inventory dashboard by
tools/site/asset_dashboard.py into asset-inventory/, and the compliance posture view by
tools/site/compliance_posture.py into compliance-posture/.

Run from the repository root: python tools/site/build.py _site [--threat-model-reports DIR]
"""
import glob, html, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import paths as EP  # noqa: E402
ARGS = [a for a in sys.argv[1:]]
TM_REPORTS = ARGS[ARGS.index('--threat-model-reports') + 1] if '--threat-model-reports' in ARGS else None
if TM_REPORTS:
    del ARGS[ARGS.index('--threat-model-reports'):ARGS.index('--threat-model-reports') + 2]
OUT = os.path.abspath(ARGS[0] if ARGS else os.path.join(ROOT, '_site'))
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
    'Privacy-Impact-Assessment': 'The assessment of each collection of personal information, its risks, its notices, and when it is reassessed.',
    'Security-Awareness-and-Training-Procedures': 'The baseline courses, the role-based curricula, and how completion is tracked and enforced.',
    'SIA-2026-0001-Coding-Agent-Memory': 'Security impact analysis of persistent memory for the coding agent.',
    'SIA-2027-0001-Intake-Code-Ownership': 'Security impact analysis of placing the application intake request type under code owner review.',
    'SIA-2030-0001-SABER-2.0-Alignment': 'Security impact analysis of aligning KESTREL to SABER 2.0 after the ATO decision.',
    'Provider-Authorization-Register': 'Every provider KESTREL inherits from, its authorization, and what KESTREL still needs a provider to confirm.',
    'Plan-of-Action-and-Milestones': 'How KESTREL tracks each weakness it will fix, escalates a slip, and closes an item only on proof.',
    'Appointment-Letter-Template': 'The form every ISSM and ISSO appointment letter takes, and how letters are issued, tracked, and reissued.',
    'Configuration-Control-Board-Decision-Log': 'Every change and document the Configuration Control Board approved, rejected, or escalated.',
    'Break-Glass-Account-Retrieval': 'Restoring administrative access when the normal identity path has failed.',
    'HSM-Security-World-Ceremony': 'Creating the HSM security world, generating hardware-held keys, and later changes to it.',
    'Incident-Response-Runbooks': 'Step-by-step procedures under the Incident Response Plan for each kind of incident.',
    'AI-Model-Selection-Records': 'How KESTREL chose each model, the candidates it weighed, and why.',
    'AI-Cyber-T-and-E-Plans': 'Each AI use case' + chr(39) + 's AI Cyber T&E plan, with its suites, thresholds, and results.',
    'AI-Regulatory-Mapping': 'Each AI framework, directive, and policy that reaches KESTREL, and the outcomes that satisfy it.',
}
GROUPS = [('Plans', lambda n: n.endswith('-Plan')),
          ('Charters and policy', lambda n: 'Charter' in n),
          ('Records', lambda n: n.startswith('SIA-') or n.endswith(('-Log', '-Register', '-Records', '-Mapping'))),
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
         card('landing-zone/', 'Landing Zone Console', '', 'The policies, the hub and spokes, the firewall rules with the data flows they carry, and the guardrail tests, read from the code itself.'),
         card('inventory/', 'Application and Model Inventory', '', 'Every application and model KESTREL builds or adopts, with its owner, mission criticality, AI use cases, and threat model.'),
         card('asset-inventory/', 'Asset Inventory Dashboard', '', 'Inventory coverage, drift between discovery and the record, and the unmanaged assets and subscriptions, from the hourly sync.'),
         card('compliance-posture/', 'Compliance Posture', '', 'Each control\'s status beside the age of its evidence, the open findings by source and severity, and the POA&M against its milestones.'),
         card('checklists/', 'STIG Checklists', '', 'Every DISA STIG checklist filed as evidence, with the status, finding, and controls of each rule.'),
         card(BOARD_URL, 'Project Board', '', 'The work items, standing in for Jira, with each one\'s phase, team, and status.'),
         card(WIKI_URL, 'Program Wiki', '', 'The program space, standing in for Confluence, where the governing documents live.'),
         card(REPO_URL, 'Repository', '', 'The configuration-controlled documents, and the sources and build scripts behind them.')]

try:
    when = subprocess.run(['git', 'log', '-1', '--format=%cs'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
except (OSError, subprocess.CalledProcessError):
    when = ''

# Hero figures, read from the documents so they stay current.
import json, math
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
outs = {o['id']: o for o in deps['outcomes']}
pairs = set()
for o in deps['outcomes']:
    for ref in o['deps']:
        parts = ref.split('.')
        targets = ['.'.join(parts[:2])] if len(parts) == 3 else [ref] if len(parts) == 2 else [x for x in outs if outs[x]['cap'] == ref]
        pairs.update((t, o['id']) for t in targets if t in outs and t != o['id'])
sctm = read(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'))
m = re.search(r'\| \*\*Total\*\* \| \*\*(\d+)\*\* \|', sctm)
n_controls = m.group(1) if m else ''
m = re.search(r'ATO decision on (\d{4}-\d{2}-\d{2})', read(os.path.join(ROOT, 'docs', '04-sip', 'index.md')))
ato = m.group(1) if m else ''
stats = [(str(len(outs)), 'outcomes'), (n_controls, 'controls'), (str(len(pairs)), 'dependencies'), (str(len(pages)), 'governing documents')]
stats_html = ''.join(f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in stats if v)

# The timeline: the four phases, then the carried work and operations once the build
# runs past Phase 4, with the interim authorization and the ATO decision placed on it.
from datetime import date, timedelta
import yaml
sys.path.insert(0, os.path.join(ROOT, 'tools', 'github'))
import issues as I  # noqa: E402
ph = deps['phases']
# Phase 5 runs inside the ATO term, so it is named on the ATO term's bar rather than drawn over it.
segs = [(v['start'], v['end'], f'p{k}', f'Phase {k}', v['name']) for k, v in sorted(ph.items()) if k != '5']
carried_to = getattr(I, 'CARRIED_TO', None)
stops = [d for d, _ in getattr(I, 'OPERATIONS', [])]
iatt = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'authorization', 'iatt.yaml'), encoding='utf-8'))['decision']
ato_rec = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'authorization', 'ato.yaml'), encoding='utf-8'))
decided = ato_rec['decision'].get('decided')
close_end = stops[-1] if stops else carried_to
if close_end:
    segs.append(((date.fromisoformat(ph['4']['end']) + timedelta(days=1)).isoformat(), close_end, 'pc', 'Close-out', 'Carried work and operations'))
if decided:
    segs.append((str(ato_rec['decision']['effective']), str(ato_rec['decision']['ends']), 'po', 'ATO term',
                 ato_rec['decision']['id'] + (', with Phase 5, ' + ph['5']['name'] if '5' in ph else '')))
marks = [(str(iatt['granted']), 'Interim authorization')]
marks.append((str(decided), f"{ato_rec['decision']['id']} decision") if decided else (ato, 'ATO decision, planned'))
t0, t1 = date.fromisoformat(segs[0][0]), date.fromisoformat(segs[-1][1])
span = (t1 - t0).days
pos = lambda d: 100 * (date.fromisoformat(d) - t0).days / span
bars = ''.join(
    f'<div class="phase {c}" style="left:{pos(a):.2f}%;width:{pos(b) - pos(a):.2f}%">'
    f'<b>{html.escape(n)}</b><span>{html.escape(t)}</span></div>' for a, b, c, n, t in segs)
marks_html = ''.join(
    f'<div class="ato{" r" if pos(d) > 75 else ""}" style="left:{pos(d):.2f}%"><span>{html.escape(l)}<br>{d}</span></div>'
    for d, l in marks if d)
timeline = (f'<div class="timeline" aria-label="From {segs[0][0]} to {segs[-1][1]}: '
            + ', '.join(f'{n} to {b}' for a, b, c, n, t in segs) + '. '
            + ', '.join(f'{l} {d}' for d, l in marks if d) + '">'
            f'<div class="track">{bars}{marks_html}</div>'
            f'<div class="ends"><span>{segs[0][0][:7]}</span><span>{segs[-1][1][:7]}</span></div></div>')

# A faint picture of the real dependency network: phases as rings, focus areas as sectors.
fas = list(deps['focus_areas'])
pill = {'Protect': '#8fb0cf', 'Operate': '#e07a4f', 'Manage': '#e3a83a'}
by = {}
for o in deps['outcomes']:
    by.setdefault((o['fa'], o['start']), []).append(o['id'])
# Ring spacing shrinks when a fifth phase is drawn, so the outer ring stays inside the view box.
STEP = 52 if len(ph) <= 4 else 42
xy = {}
for (fa, p), ids in by.items():
    i = fas.index(fa)
    for j, oid in enumerate(ids):
        a = (i + (j + 0.5) / len(ids) * 0.86 + 0.07) / len(fas) * 2 * math.pi - math.pi / 2
        r = 70 + p * STEP + (j % 3) * 9
        xy[oid] = (300 + r * math.cos(a), 300 + r * math.sin(a))
lines = ''.join(f'<line x1="{xy[a][0]:.1f}" y1="{xy[a][1]:.1f}" x2="{xy[b][0]:.1f}" y2="{xy[b][1]:.1f}"/>' for a, b in sorted(pairs))
dots = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{pill[deps["focus_areas"][outs[k]["fa"]]["pillar"]]}"/>' for k, (x, y) in xy.items())
rings = ''.join(f'<circle cx="300" cy="300" r="{70 + p * STEP + 9}" />' for p in sorted(int(k) for k in ph))
art = (f'<svg class="art" viewBox="0 0 600 600" aria-hidden="true"><g class="rings">{rings}</g>'
       f'<g class="links">{lines}</g><g>{dots}</g></svg>')

# Progress: Phase 1 activities done against how far the demo clock is into the phase,
# and the latest work, read from the evidence records so each new record appears here.
clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
board = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
cur = next((k for k, v in sorted(ph.items()) if v['start'] <= clock <= v['end']), '1')
in_phase = [a for a, v in deps['activities'].items() if str(v['phase']) == cur and board.get(a) != 'Closed']
# Work finished ahead of its phase counts toward the current one, and is called out.
ahead = [a for a, v in deps['activities'].items() if int(v['phase']) > int(cur) and board.get(a) == 'Done']
in_phase += ahead
done_phase = sum(board.get(a) == 'Done' for a in in_phase)
p0, p1 = date.fromisoformat(ph[cur]['start']), date.fromisoformat(ph[cur]['end'])
elapsed = max(0, min(100, 100 * (date.fromisoformat(clock) - p0).days / (p1 - p0).days))
pct = 100 * done_phase / len(in_phase) if in_phase else 0
recs = []
for f in glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', 'README.md')):
    t = read(f)
    m, d, s = re.search(r'^# (\S+): (.+)$', t, re.M), re.search(r'\| As of \| (\d{4}-\d{2}-\d{2})', t), re.search(r'\| Story \| \[([^\]]+)\]', t)
    if m and d:
        recs.append((d.group(1), m.group(1), m.group(2), s.group(1) if s else '', os.path.basename(os.path.dirname(f))))
recs.sort(key=lambda r: (r[0], [int(x) if x.isdigit() else x for x in re.split(r'[.-]', r[1])]), reverse=True)
latest = [r for r in recs if r[0] == recs[0][0]] if recs else []
earlier = len(recs) - len(latest)
SHOWN_LATEST = 10
items = ''.join(
    f'<li><a href="{REPO_URL}/tree/main/{html.escape(EP.rel(d))}"><span class="rid">{html.escape(i)}</span>'
    f'<span class="rt">{html.escape(t)}</span></a></li>' for _, i, t, _, d in sorted(latest, key=lambda r: r[1])[:SHOWN_LATEST])
if len(latest) > SHOWN_LATEST:
    items += f'<li class="more">and {len(latest) - SHOWN_LATEST} more from the same day</li>'
progress = f"""<section class="progress" aria-labelledby="progress-h">
<h2 id="progress-h">Progress</h2>
<p class="lede">Where the build stands on the demo clock, {clock}, read from the board and the evidence records.</p>
<div class="prog">
  <div class="meter-box">
    <p class="big"><b>{done_phase}</b> of {len(in_phase)} Phase {cur} activities done</p>
    <div class="meter" role="img" aria-label="{pct:.0f}% of Phase {cur} activities done, {elapsed:.0f}% of the phase elapsed">
      <div class="fill" style="width:{max(pct, 0.6):.2f}%"></div>
      <div class="now" style="left:{elapsed:.2f}%"><span>{clock}</span></div>
    </div>
    <div class="ends"><span>{ph[cur]['start']}</span><span>Phase {cur}, {html.escape(ph[cur]['name'])}</span><span>{ph[cur]['end']}</span></div>
    <p class="note">The bar is activities done. The marker is how far the clock is into the phase.{f' Includes {len(ahead)} activit{"y" if len(ahead) == 1 else "ies"} from a later phase, finished early.' if ahead else ''}</p>
  </div>
  <div class="recent">
    <p class="big">Latest work, {latest[0][0] if latest else ''}</p>
    <ul>{items}</ul>
    <p class="note"><a href="{REPO_URL}/tree/main/evidence">All {len(recs)} evidence records</a>{f', including {earlier} from earlier' if earlier else ''}.</p>
  </div>
</div>
</section>"""

# Once no activity through Phase 4 is open, the build is over and the section shows operations
# instead: the authorization in force, its conditions, the recurring cycles, and the POA&M.
# Phase 5 holds work the SABER added after the ATO decision, which runs during operations.
operating = all(board.get(a) in ('Done', 'Closed') for a, v in deps['activities'].items() if v['phase'] != 5)
if operating and decided:
    d = ato_rec['decision']
    eff, ends = str(d['effective']), str(d['ends'])
    term = (date.fromisoformat(ends) - date.fromisoformat(eff)).days
    used = max(0, min(100, 100 * (date.fromisoformat(clock) - date.fromisoformat(eff)).days / term))
    conds = ato_rec.get('conditions') or []
    open_c = [c for c in conds if str(c.get('status')).lower() != 'closed']
    next_due = min((c['due'] for c in open_c if c.get('due')), default=None)
    excl = sum(x.get('status') == 'in force' for x in ato_rec.get('exclusions') or [])
    holds = sum(h.get('status') == 'in force' for h in ato_rec.get('hold_points') or [])
    cyc = json.load(open(os.path.join(ROOT, 'tools', 'github', 'state', 'recurring.json'), encoding='utf-8'))
    due_now = [v for v in cyc.values() if v['due'] <= clock]
    on_time = sum(1 for v in due_now if v.get('closed') and v['closed'] <= v['due'])
    late = sum(1 for v in due_now if v.get('closed') and v['closed'] > v['due'])
    past_due = sum(1 for v in due_now if not v.get('closed'))
    poam = [i for i in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8')).get('items') or []
            if i['status'] != 'Completed']
    slipped = sum(1 for i in poam if (next((m['due'] for m in i['milestones'] if not m.get('done')), i['scheduled_completion'])) < date.fromisoformat(clock))
    plural = lambda n, w: f'{n} {w}' + ('' if n == 1 else 's')
    none = lambda n: str(n) if n else 'none'
    facts = [
        (f'{len(open_c)} of {len(conds)}', 'conditions open' + (f', the next due {next_due}' if next_due else '')),
        (str(excl), ('exclusion' if excl == 1 else 'exclusions') + f' and {plural(holds, "hold point")} in force'),
        (f'{on_time} of {len(due_now)}', f'recurring cycles closed on time, {late} late, {none(past_due)} past due'),
        (str(len(poam)), f'open POA&M items, {none(slipped)} past a milestone date'),
    ]
    facts_html = ''.join(f'<li><b>{html.escape(v)}</b> {html.escape(t)}</li>' for v, t in facts)
    later = sum(1 for v in deps['activities'].values() if v['phase'] == 5)
    done_line = ('Every activity through Phase 4 is done, and '
                 f"{(str(later) + (' activity' if later == 1 else ' activities'))} the SABER added after the ATO decision {'is' if later == 1 else 'are'} planned in Phase 5."
                 if later else 'Every activity is done.')
    progress = f"""<section class="progress" aria-labelledby="progress-h">
<h2 id="progress-h">Operations</h2>
<p class="lede">{done_line} Where KESTREL stands on the demo clock, {clock}, read from the authorization record, the recurring cycles, and the POA&amp;M.</p>
<div class="prog">
  <div class="meter-box">
    <p class="big"><a href="{REPO_URL}/blob/main/{html.escape(d['record'])}">{html.escape(d['id'])}</a>, {html.escape(d['result'][0].lower() + d['result'][1:]).replace('authorize ', 'authorized ', 1)}</p>
    <div class="meter" role="img" aria-label="{used:.0f}% of the authorization term used, {eff} to {ends}">
      <div class="fill" style="width:{max(used, 0.6):.2f}%"></div>
      <div class="now{' l' if used < 10 else ' r' if used > 90 else ''}" style="left:{used:.2f}%"><span>{clock}</span></div>
    </div>
    <div class="ends"><span>{eff}</span><span>Authorization term</span><span>{ends}</span></div>
    <ul class="facts">{facts_html}</ul>
    <p class="note">Reauthorization package due {d['reauthorization']['package_due']}, decision by {d['reauthorization']['decision_by']}. <a href="compliance-posture/">Compliance posture</a>.</p>
  </div>
  <div class="recent">
    <p class="big">Latest work, {latest[0][0] if latest else ''}</p>
    <ul>{items}</ul>
    <p class="note"><a href="{REPO_URL}/tree/main/evidence">All {len(recs)} evidence records</a>{f', including {earlier} from earlier' if earlier else ''}.</p>
  </div>
</div>
</section>"""

sections = [('Core documents', 'The authorization documents, in the order the RMF produces them.', core)]
sections += [(g, '', groups[g]) for g, _ in GROUPS if groups[g]]
sections.append(('Tools', '', tools))
body = progress + '\n' + '\n'.join(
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
main {{ max-width: 1100px; margin: 0 auto; padding: 8px 24px 48px; }}
/* The hero is the brand band, drawn in the logo's own navy, rust, gold, and cream in both themes. */
.hero {{
  position: relative; overflow: hidden; color: #f2e4cc;
  background: radial-gradient(120% 140% at 85% 20%, #2a3a4d 0%, #1d2733 45%, #121a23 100%);
  border-bottom: 3px solid #c2552b;
}}
.hero-in {{ position: relative; z-index: 1; max-width: 1100px; margin: 0 auto; padding: 44px 24px 34px; }}
.art {{ position: absolute; right: -90px; top: 50%; transform: translateY(-50%); width: 640px; height: 640px; opacity: .55; z-index: 0; }}
.art .rings circle {{ fill: none; stroke: #5a7896; stroke-opacity: .35; stroke-dasharray: 2 5; }}
.art .links line {{ stroke: #8fb0cf; stroke-opacity: .07; stroke-width: 1; }}
.eyebrow {{ font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: #e3a83a; margin: 0 0 14px; font-weight: 600; }}
.brand {{ display: flex; gap: 20px; align-items: center; }}
.brand img {{ width: 92px; height: 92px; flex: none; filter: drop-shadow(0 6px 18px rgba(0,0,0,.45)); }}
h1 {{ margin: 0; font-weight: 800; letter-spacing: .06em; font-size: 54px; line-height: 1; color: #fff8ec; }}
h1 small {{ display: block; font-size: 17px; font-weight: 500; letter-spacing: .02em; color: #c9b99c; margin-top: 8px; }}
.tagline {{ font-size: 19px; line-height: 1.45; max-width: 34em; margin: 22px 0 0; color: #f2e4cc; }}
.cta {{ display: flex; flex-wrap: wrap; gap: 10px; margin: 24px 0 0; }}
.cta a {{ text-decoration: none; font-weight: 600; font-size: 14px; padding: 10px 16px; border-radius: 8px; border: 1px solid rgba(242,228,204,.35); color: #f2e4cc; }}
.cta a.primary {{ background: #c2552b; border-color: #c2552b; color: #fff; }}
.cta a:hover {{ border-color: #e3a83a; }}
.cta a.primary:hover {{ background: #a94823; }}
.cta a:focus-visible {{ outline: 2px solid #e3a83a; outline-offset: 2px; }}
.stats {{ display: flex; flex-wrap: wrap; gap: 10px 34px; margin: 30px 0 0; }}
.stat b {{ display: block; font-size: 34px; font-weight: 750; color: #fff8ec; line-height: 1.1; font-variant-numeric: tabular-nums; }}
.stat span {{ font-size: 13px; color: #c9b99c; }}
.timeline {{ margin: 30px 0 0; max-width: 760px; }}
.track {{ position: relative; height: 46px; }}
.phase {{ position: absolute; top: 0; height: 46px; padding: 6px 8px; border-radius: 6px; overflow: hidden; border-right: 2px solid #1d2733; }}
.phase b {{ display: block; font-size: 12px; color: #fff8ec; }}
.phase span {{ display: block; font-size: 11px; color: #f2e4cc; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; opacity: .85; }}
.p1 {{ background: rgba(90,120,150,.55); }} .p2 {{ background: rgba(90,120,150,.42); }}
.p3 {{ background: rgba(194,85,43,.5); }} .p4 {{ background: rgba(90,120,150,.28); }}
.ato {{ position: absolute; top: -6px; bottom: -6px; width: 0; border-left: 2px solid #e3a83a; }}
.ato span {{ position: absolute; left: 6px; top: 52px; font-size: 11px; color: #e3a83a; white-space: nowrap; line-height: 1.3; }}
.ends {{ display: flex; justify-content: space-between; font-size: 11px; color: #c9b99c; margin-top: 30px; }}
.notional {{ color: #a99a7f; font-size: 12px; margin: 18px 0 0; }}
.progress .prog {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; margin-top: 10px; }}
.meter-box, .recent {{ background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
.big {{ margin: 0 0 12px; font-weight: 600; }}
.big b {{ font-size: 28px; font-variant-numeric: tabular-nums; margin-right: 2px; }}
.meter {{ position: relative; height: 12px; border-radius: 6px; background: var(--border); margin: 26px 0 0; }}
.meter .fill {{ height: 100%; border-radius: 6px; background: var(--accent); }}
.meter .now {{ position: absolute; top: -6px; bottom: -6px; border-left: 2px solid var(--text-primary); }}
.meter .now span {{ position: absolute; bottom: 20px; left: 0; transform: translateX(-50%); font-size: 11px; color: var(--text-secondary); white-space: nowrap; font-variant-numeric: tabular-nums; }}
.progress .ends {{ display: flex; justify-content: space-between; gap: 8px; color: var(--text-muted); margin-top: 8px; font-size: 12px; }}
.note {{ color: var(--text-muted); font-size: 12px; margin: 12px 0 0; }}
.facts {{ list-style: none; padding: 0; margin: 14px 0 0; font-size: 13px; color: var(--text-secondary); }}
.facts li {{ padding: 4px 0; }} .facts li + li {{ border-top: 1px solid var(--border); }}
.facts b {{ color: var(--text-primary); font-variant-numeric: tabular-nums; margin-right: 2px; }}
.big a {{ color: var(--accent); }}
.pc {{ background: rgba(90,120,150,.18); }} .po {{ background: rgba(227,168,58,.35); }}
.ato.r span {{ left: auto; right: 6px; text-align: right; }}
.meter .now.l span {{ transform: none; }} .meter .now.r span {{ transform: translateX(-100%); }}
.note a {{ color: var(--accent); }}
.recent ul {{ list-style: none; padding: 0; margin: 0; }}
.recent li + li {{ border-top: 1px solid var(--border); }}
.recent li a {{ display: flex; gap: 12px; padding: 6px 0; text-decoration: none; color: var(--text-primary); font-size: 14px; }}
.recent li a:hover .rt {{ text-decoration: underline; text-underline-offset: 3px; }}
.recent li a:focus-visible {{ outline: 2px solid var(--focus); outline-offset: 2px; border-radius: 4px; }}
.recent li.more {{ padding: 6px 0; color: var(--text-muted); font-size: 13px; }}
.rid {{ flex: none; width: 70px; color: var(--text-secondary); font-variant-numeric: tabular-nums; font-size: 13px; }}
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
  main {{ padding: 8px 16px 40px; }}
  .cards {{ grid-template-columns: minmax(0, 1fr); }}
  .progress .prog {{ grid-template-columns: minmax(0, 1fr); }}
  .progress .ends span:nth-child(2) {{ display: none; }}
  .hero-in {{ padding: 32px 16px 26px; }}
  .art {{ right: -260px; opacity: .3; }}
  .brand img {{ width: 64px; height: 64px; }}
  h1 {{ font-size: 40px; }}
  .tagline {{ font-size: 17px; }}
  .stat b {{ font-size: 28px; }}
  .phase span {{ display: none; }}
}}
@media (prefers-reduced-motion: no-preference) {{
  .art {{ animation: drift 120s linear infinite; }}
  @keyframes drift {{ from {{ transform: translateY(-50%) rotate(0deg); }} to {{ transform: translateY(-50%) rotate(360deg); }} }}
}}
</style>
</head>
<body>
<div class="hero">
  {art}
  <div class="hero-in">
    <p class="eyebrow">Notional system &middot; The SABER applied</p>
    <div class="brand"><img src="kestrel-mark.svg" alt="KESTREL logo"><h1>KESTREL<small>Program Documents</small></h1></div>
    <p class="tagline">An unmanned aircraft ISR system, carried by its PMO ISSE from categorization to a System Security Plan, with every decision traced through the SABER.</p>
    <div class="cta">
      <a class="primary" href="{REPO_URL}/blob/main/docs/06-ssp/index.md">Read the SSP</a>
      <a href="dependencies/">Explore dependencies</a>
      <a href="threat-models/">Threat models</a>
      <a href="{BOARD_URL}">Open the board</a>
    </div>
    <div class="stats">{stats_html}</div>
    {timeline}
    <p class="notional">KESTREL is fictional. Nothing here describes a real program, real data, or a real authorization.</p>
  </div>
</div>
<main>
{body}
<footer>Built from the repository{f' on {when}' if when else ''}.</footer>
</main>
</body>
</html>
"""

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
shutil.copy(os.path.join(ROOT, 'docs', 'assets', 'kestrel-mark.svg'), OUT)
# Evidence reports that are web pages, such as an OpenSCAP report, are served from the site,
# since GitHub shows large files only as raw text.
reports = glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', '*.html'))
for r in reports:
    dest = os.path.join(OUT, 'evidence', os.path.basename(os.path.dirname(r)))
    os.makedirs(dest, exist_ok=True)
    shutil.copy(r, dest)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'sip', 'graph.py'), os.path.join(OUT, 'dependencies')], check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'landing_zone.py'), os.path.join(OUT, 'landing-zone', 'index.html')], check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'checklists.py'), os.path.join(OUT, 'checklists', 'index.html')], check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'threat_models.py'), os.path.join(OUT, 'threat-models')] + ([TM_REPORTS] if TM_REPORTS else []), check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'inventory.py'), os.path.join(OUT, 'inventory', 'index.html')], check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'asset_dashboard.py'), os.path.join(OUT, 'asset-inventory', 'index.html')], check=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'site', 'compliance_posture.py'), os.path.join(OUT, 'compliance-posture', 'index.html')], check=True)
print(f'{OUT}: homepage with {len(core)} core documents and {len(pages)} wiki pages')
