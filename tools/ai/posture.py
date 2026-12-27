"""The AI/ML Governance Posture Report. GV-4.4.4.

The report draws every figure from the register that owns it and recomputes none:
  use cases and their tiers      tools/ai/use-cases.yaml (AI/ML Use Case Inventory)
  decisions, conditions, escalations
                                 tools/ai/board.yaml (Review Board Decision Tracking)
  supplier tiers and findings    tools/ai/vendor-risk.yaml (Vendor/Model Risk Tiering, and
                                 the Escalation and Remediation Register)
  regulatory gaps                the charter's Section 5 gap table (Regulatory Mapping)
  the AI threat ranking          threat-models/ai-assessment.yaml (Program-Level AI Threat
                                 Assessment)
  security assistant accuracy    tools/ai/assistant-samples.yaml, against each assistant's
                                 thresholds in use-cases.yaml (AI Assistance in Security
                                 Functions)
  the model inventory            infra/inventory/applications.yaml, the Assets model
                                 records Model Registration and Inventory Logging completes
build.py writes the tables into the charter's Section 8 on every change. Each quarter
the PMO ISSE runs --export, which writes the same tables with the demo clock's date as a
dated record the AO and the steering committee read without access to any register, and
converts it to PDF for the steering committee's pack.

Run from the repository root: python tools/ai/posture.py --export evidence/GV/GV-4/GV-4.4/GV-4.4.4/<quarter>.md
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md')
TIERS = ['High', 'Moderate', 'Low']


def load():
    y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
    return {'use_cases': y('tools', 'ai', 'use-cases.yaml'), 'board': y('tools', 'ai', 'board.yaml'),
            'inventory': y('infra', 'inventory', 'applications.yaml'),
            'assessment': y('threat-models', 'ai-assessment.yaml'), 'samples': y('tools', 'ai', 'assistant-samples.yaml'),
            'vendor_risk': y('tools', 'ai', 'vendor-risk.yaml'),
            'charter': open(CHARTER, encoding='utf-8').read().replace('\r\n', '\n')}


def table_rows(charter, heading, first_col):
    section = charter.split(heading)[1].split('\n## ')[0]
    block = section.split(f'| {first_col} |')[1].split('\n\n')[0]
    return [[c.strip() for c in row.strip().strip('|').split('|')] for row in block.splitlines()[2:] if row.startswith('|')]


def measures(src):
    uc = [u for u in src['use_cases']['use_cases'] if u['status'] != 'retired']
    board = src['board']
    decided = {d['use_case'] for d in board.get('decisions', [])}
    conds = [c for d in board.get('decisions', []) for c in d.get('conditions') or []]
    open_c = [c for c in conds if not c.get('closed')]
    tm = [d['threat_model'] for d in board.get('decisions', []) if d.get('threat_model')]
    tm_open = [t for t in tm if not t.get('closed')]
    suppliers = src['vendor_risk']['suppliers']
    findings = src['vendor_risk'].get('findings') or []
    open_f = [f for f in findings if f['state'] == 'open']
    next_f = min((str(f['target']) for f in open_f), default=None)
    gaps = table_rows(src['charter'], '## 5. AI/ML Regulatory and Framework Mapping', 'Gap')
    by_tier = ', '.join(f"{t} {sum(u['tier'] == t for u in uc)}" for t in TIERS)
    earliest = min((str(c['due']) for c in open_c), default=None)
    rows = [
        ('Use cases by tier', by_tier),
        ('Use cases approved', f"{sum(u['status'] == 'approved' for u in uc)} of {len(uc)}, each under a recorded decision"),
        ('Board decision backlog', f"{sum(u['id'] not in decided for u in uc)} use cases awaiting a decision"),
        ('Board conditions', f"{len(open_c)} open of {len(conds)}" + (f", the earliest due {earliest}" if earliest else '')),
        ('Threat model conditions', f"{len(tm_open)} open of {len(tm)}"),
        ('Escalations to the steering committee', str(len(board.get('escalations') or []))),
        ('AI suppliers by tier', ', '.join(f"{t} {sum(s['ai_tier'] == t for s in suppliers)}" for t in TIERS)),
        ('Open AI supplier findings', f"{len(open_f)} open of {len(findings)}" + (f", the earliest target {next_f}" if next_f else '')),
        ('Open regulatory gaps', f"{len(gaps)}, all permanent, in Section 5"),
        ('AI threat classes rated High', ', '.join(r['class'] for r in src['assessment']['ranking']['classes'] if r['rating'] in ('High', 'Very High'))
         + f", from the ranking of {src['assessment']['ranking']['assessed']}"),
        ('Security assistant accuracy', assistants(uc, src['samples'].get('samples') or [])),
    ]
    return ['| Measure | Value |', '|---|---|'] + [f'| {a} | {b} |' for a, b in rows]


def assistants(uc, samples):
    """Each security assistant's last sample, or that it is not yet in use."""
    out = []
    for u in uc:
        for a in ([u['assistant']] if u.get('assistant') else []) + list(u.get('assistants') or []):
            label = f"{u['id']} {a['name']}" if u.get('assistants') and a.get('name') else u['id']
            mine = sorted((s for s in samples if s.get('use_case') == u['id'] and s.get('scope', a.get('name')) == a.get('name') and not s.get('not_in_use')),
                          key=lambda s: str(s.get('drawn')))
            if not mine:
                out.append(f"{label} not yet sampled" + ('' if a.get('in_use') else ', not yet in use'))
                continue
            items = mine[-1].get('items') or []
            n = len(items) or 1
            miss = 100 * sum(bool(i.get('missed')) for i in items) / n
            unsup = 100 * sum(bool(i.get('unsupported')) for i in items) / n
            out.append(f"{label} in {mine[-1]['quarter']}: {miss:.0f} percent missed, {unsup:.0f} percent unsupported")
    return '. '.join(out) or 'No security assistant is in use'


def models(src):
    inv = src['inventory']
    uc = {u['id']: u for u in src['use_cases']['use_cases']}
    out = ['| Model | Vendor or publisher | Assets record | Approved environments | Accountable owner | Mission criticality | Classification | Use cases | Status |',
           '|---|---|---|---|---|---|---|---|---|']
    for key, m in inv['models'].items():
        where = m.get('segment') or m.get('system')
        if m.get('origin') == 'third-party':
            # A vendor-hosted model registered under GV-4.6.3, listing the use cases still on it.
            cases = ', '.join(sorted(u for u, x in uc.items() if key in x['models'] and x['status'] != 'retired'))
            certified = ', '.join(m.get('certified') or []) or 'none'
            out.append(f"| {m['name']} | {m['vendor'].capitalize()} | {m['assets']} | {where}, at version {m['version']} | {m['product_owner']} | "
                       f"{m['mission_criticality']} | {m['classification']} | {cases} | Registered, certified for {certified} |")
            continue
        cases = ', '.join(sorted(m.get('use_cases', [])))
        out.append(f"| {m['name']} | KESTREL | {m['assets']} | {where} | {m['product_owner']} | {m['mission_criticality']} | "
                   f"{m['classification']} | {cases} | {m['lifecycle'].capitalize()}, not yet certified |")
    for key in inv.get('vendor_models', {}):
        cases = ', '.join(sorted(u for u, x in uc.items() if key in x['models'] and x['status'] != 'retired'))
        name = src['use_cases']['models'].get(key, key)
        out.append(f"| {name} | Microsoft | None until registered | Azure OpenAI in KESTREL's tenant | ML Team lead | "
                   f"From its registration | CUI | {cases} | Not yet registered, pending GV-4.6.3 |")
    return out


def tables(src=None):
    src = src or load()
    return {'posture-measures': measures(src), 'posture-models': models(src)}


if __name__ == '__main__':
    if sys.argv[1:2] != ['--export'] or len(sys.argv) != 3:
        sys.exit(__doc__)
    clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    t = tables()
    text = (f'# AI/ML Governance Posture Report, as of {clock}\n\n'
            '> **Notional system.** KESTREL is fictional. This record is the quarterly export of the AI/ML Governance Charter\'s Section 8.\n\n'
            '## Measures\n\n' + '\n'.join(t['posture-measures']) + '\n\n## Model inventory\n\n' + '\n'.join(t['posture-models']) + '\n')
    open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(text)
    print(f'Wrote the posture report as of {clock} to {sys.argv[2]}')
