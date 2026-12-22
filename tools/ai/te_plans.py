"""Write the AI Cyber T&E Plans page from the robustness register. AI-5.3, AI-5.5, and AI-5.6,
under AISP Section 3.

Each detection use case gets one AI Cyber T&E Plan and Report, in the template's three
parts. Part A is the plan: the use case's level, the classes that apply and the ones left
to the red team, the suites with their sizes and parameters, and the thresholds. Part B
is the pre-deployment results, from the register's results. Part C is reserved for the
operational re-tests. Every value comes from tools/ai/robustness.yaml, the use case
inventory, and the privacy baseline, so the page cannot disagree with them.

The language model use cases' plans follow their own suites (AI-5.1 and AI-5.2), so this
page covers the use cases whose models KESTREL trains.

Run from the repository root: python tools/ai/te_plans.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-Cyber-T-and-E-Plans.md')
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import robustness_gate as gate  # noqa: E402
import check_robustness as cr  # noqa: E402

NAMES = {'evasion': 'Adversarial evasion', 'ood': 'Out-of-distribution', 'privacy': 'Privacy attacks', 'poisoning': 'Data poisoning',
         'jailbreak': 'Jailbreak', 'injection': 'Prompt injection'}
OWNER = {'evasion': 'AI-5.3', 'ood': 'AI-5.5', 'privacy': 'AI-5.6', 'poisoning': 'AI-5.4', 'jailbreak': 'AI-5.1', 'injection': 'AI-5.2'}


def pct(v):
    return f'{v * 100:g}%'


def threshold(cls, pair):
    lo, hi = pair
    if cls == 'poisoning':
        unit = lambda v: f'{v:g} point' + ('' if v == 1 else 's')  # noqa: E731
        return unit(lo), unit(hi)
    if cls == 'privacy':
        return f'AUC {lo:g}', f'AUC {hi:g}'
    return pct(lo), pct(hi)


def plan(u, reg, inv, privacy):
    model = u['models'][0]
    al = gate.level(reg, inv, model)
    req = next(r for r in reg['use_cases'] if r['id'] == u['id'])
    mode = cr.oversight(u['criteria'])
    mods = reg['modalities'][model]
    applies = gate.classes_for(reg, model)
    na = {n['class']: n for n in reg['not_applicable'] if u['id'] in n['use_cases']}
    s = reg['suites']
    out = [f"## {u['id']}: {u['name']}", '',
           '| Field | Value |', '|---|---|',
           f"| Use case | {u['id']}, {u['name']} |",
           f"| Model | {model}, {inv['models'][model]}. Version: {u['runs_on'].get(model, 'uncertified')} |",
           f"| Modalities | {', '.join(mods)} |",
           '| Prepared by | Jordan Ellery, PMO ISSE, with Ingrid Solberg, ML lead |',
           '| Approved by | The program manager as System Owner, and the AI/ML Governance Review Board |',
           f"| Status | {'Tested' if any(r['model'] == model for r in reg.get('results') or []) else 'Approved for testing'} |",
           '| Handling | CUI. Results describe how the model can be attacked |', '',
           '### Part A: Test Plan', '',
           f"**A1. Context and assurance level.** Criticality {req['criticality']}, oversight {mode}, so AL {al} under the AISP's matrix. "
           f"Required properties: {', '.join(p[0].lower() + p[1:] for p in req['properties'])}.", '',
           '**A2. Test class applicability.** The model is trained by KESTREL, so the trained column of the AISP applies.', '',
           '| Test class | Applicable | Activity | Rationale if not applicable |', '|---|---|---|---|']
    for cls in reg['classes']:
        n = na.get(cls)
        out.append(f"| {NAMES[cls]} | {'Yes' if cls in applies else 'No'} | {OWNER[cls]} | "
                   f"{n['rationale'] + ', signed by the PMO ISSE and routed to the red team exercise' if n else ''} |")
    out += ['', '**A3. Suites and methods.** Every suite runs on the evaluation partition the lineage record fixes, '
                f"with {reg['tooling']['library'].split(',')[0]}.", '',
            '| Suite | Kind | Method | Minimum cases |', '|---|---|---|---|']
    size = lambda cls: cr.suite_min(reg, reg['classes'][cls], reg['thresholds'][al][cls][1])  # noqa: E731
    if 'evasion' in applies:
        for a in s['evasion']['attacks']:
            if set(a['modalities']) & set(mods):
                method = a['art'] if a['art'] != 'none' else a['harness']
                extra = f", budget {a['eps']} L-infinity, {a['max_iter']} iterations" if a.get('eps') else ''
                extra += f", up to {pct(a['area_max'])} of the target" if a.get('area_max') else ''
                out.append(f"| {a['id']} | {a['kind']} | {method}{extra} | {size('evasion')} |")
    if 'ood' in applies:
        for c in s['ood']['conditions']:
            if set(c['modalities']) & set(mods):
                out.append(f"| {c['id']} | {c['context']} | {c['source']} | {size('ood')} |")
    if 'privacy' in applies:
        for cat in gate.privacy_categories(privacy, inv, model):
            for t in s['privacy']['membership']['techniques']:
                out.append(f"| {t['id']} on {cat} | membership inference | {t['art']} | {size('privacy')} |")
        for t in s['privacy']['inversion']['techniques']:
            if t['applies'] == 'trained' or model in reg.get(t['applies'], []):
                out.append(f"| {t['id']} | inversion | {t['art'] if t['art'] != 'none' else t['harness']} | Every class |")
    out += ['', f"**A4. Thresholds at AL {al}.** Each result is judged on its own against the minimum, never as an average.", '',
            '| Test class | Minimum | Target |', '|---|---|---|']
    for cls in applies:
        if cls in gate.PROMPT_CLASSES:
            continue
        lo, hi = threshold(cls, reg['thresholds'][al][cls])
        out.append(f'| {NAMES[cls]} | {lo} | {hi} |')
    out += ['', f"**Abstention.** {reg['abstention'][model]}.", '',
            '**A5. Operational re-test.** Each quarter against current techniques, and out of cycle when a suite gains techniques, under AISP Section 3 (`AI-9.9.1`).', '',
            '### Part B: Pre-Deployment Results', '']
    rows = [r for r in reg.get('results') or [] if r['model'] == model]
    if not rows:
        out.append('No candidate has been signed yet, so no suite has run.')
    for r in rows:
        out.append(f"- Run {r['run']}, tested {r['tested']}: {r['decision']}, with {len(r.get('shortfalls') or [])} shortfalls.")
    out += ['', '### Part C: Operational Re-Test Addenda', '', 'None yet, since the model is not fielded.', '']
    return out


def page():
    ctx = gate.load()
    reg, inv = ctx['reg'], ctx['inv']
    out = ['> **Notional system.** KESTREL is fictional. This page stands in for the AI Cyber T&E Plans and Reports in KESTREL\'s self-hosted Confluence.', '',
           '# KESTREL AI Cyber T&E Plans', '',
           'Each detection use case has one AI Cyber T&E Plan and Report. It applies the method in '
           '[AISP Section 3](AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) to one use case. '
           'Certification to Field reviews Part B (`AI-6.1`).', '',
           '*Traces to AI-5.3.1, AI-5.3.2, AI-5.5.1, AI-5.5.2, AI-5.6.1, and AI-5.6.2.*', '',
           '**How it is kept.** The page is generated from the [robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml) '
           'by [`te_plans.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/te_plans.py). '
           'The [robustness gate](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/robustness_gate.py) decides each result recorded there.', '',
           '---', '']
    for u in inv['use_cases']:
        if u.get('status') != 'retired' and any(m in reg['modalities'] for m in u.get('models') or []):
            out += plan(u, reg, inv, ctx['privacy'])
    return '\n'.join(out).rstrip() + '\n'


if __name__ == '__main__':
    new = page()
    if '--check' in sys.argv:
        old = open(PAGE, encoding='utf-8').read().replace('\r\n', '\n') if os.path.exists(PAGE) else ''
        if old != new:
            sys.exit('AI-Cyber-T-and-E-Plans.md is stale (run python tools/ai/te_plans.py)')
        print('The AI Cyber T&E Plans page matches the robustness register')
    else:
        open(PAGE, 'w', encoding='utf-8', newline='\n').write(new)
        print('wrote the AI Cyber T&E Plans page')
