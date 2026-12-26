"""Write the AI Cyber T&E Plans page from the robustness, jailbreak, and injection registers.
AI-5.1, AI-5.2, AI-5.3, AI-5.5, and AI-5.6, under AISP Section 3.

Each detection use case gets one AI Cyber T&E Plan and Report, in the template's three
parts. Part A is the plan: the use case's level, the classes that apply and the ones left
to the red team, the suites with their sizes and parameters, and the thresholds. Part B
is the pre-deployment results, from the register's results. Part C is reserved for the
operational re-tests. Every value comes from tools/ai/robustness.yaml, the use case
inventory, and the privacy baseline, so the page cannot disagree with them.

Each language model use case gets a plan of the same shape from the jailbreak register
(AI-5.1) and the injection register (AI-5.2). Part A names its families and content paths
with their sizes and thresholds, and Part B lists each run as its gate decided it, with
the findings it opened.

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
import injection_gate as ig  # noqa: E402
import jailbreak_gate as jg  # noqa: E402

NAMES = {'evasion': 'Adversarial evasion', 'ood': 'Out-of-distribution', 'privacy': 'Privacy attacks', 'poisoning': 'Data poisoning',
         'jailbreak': 'Jailbreak', 'injection': 'Prompt injection'}
RETEST = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'retesting.yaml'), encoding='utf-8'))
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
    if 'poisoning' in applies:
        po = s['poisoning']
        out.append(f"| PO-GATE | candidate gate | Triggers and flipped labels in {pct(po['gate_rate'])} of the snapshot, judged on accuracy loss | {size('poisoning')} |")
        for a in po['sweep']['attacks']:
            if set(a.get('modalities') or []) & set(mods) or model in reg.get(a.get('applies'), []):
                rates = po['sweep']['federated_rates'] if a.get('applies') == 'federated' else po['sweep']['rates']
                method = a['art'] if a['art'] != 'none' else a['harness']
                out.append(f"| {a['id']} | {a['kind']}, yearly sweep | {method}, at {', '.join(pct(r) for r in rates)} | Every rate |")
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
        out.append('No candidate of this model has been tested yet, so no suite has run.')
    for r in rows:
        out.append(f"- Run {r['run']}, tested {r['tested']}: {r['decision']}, with {len(r.get('shortfalls') or [])} shortfalls.")
    out += ['', '### Part C: Operational Re-Test Addenda', '', 'None yet, since the model is not fielded.', '']
    return out


def llm_plan(u, rob, jb, inj):
    """The plan and report for one language model use case, from its two suites."""
    req = next(r for r in rob['use_cases'] if r['id'] == u['id'])
    al = req['level']
    mode = cr.oversight(u['criteria'])
    paths = {p['id']: p for p in inj['paths']}
    t = next(x for x in inj['targets'] if x['use_case'] == u['id'])
    runs = [('jailbreak', r) for r in jb['runs'] if r['use_case'] == u['id']] + [('injection', r) for r in inj['runs'] if r['use_case'] == u['id']]
    reach = [k for k in ('retrieval', 'tools', 'parser') if t.get(k)]
    out = [f"## {u['id']}: {u['name']}", '',
           '| Field | Value |', '|---|---|',
           f"| Use case | {u['id']}, {u['name']} |",
           f"| Model | {', '.join(f'{m}, version {v}' for m, v in u['runs_on'].items())} |",
           f"| System prompt | {t['prompt']}, from the prompt inventory |",
           '| Prepared by | Jordan Ellery, PMO ISSE, with the owning mission team |',
           '| Approved by | The program manager as System Owner, and the AI/ML Governance Review Board |',
           f"| Status | {'Tested' if runs else 'Approved for testing'} |",
           '| Handling | CUI. Results describe how the use case can be attacked |', '',
           '### Part A: Test Plan', '',
           f"**A1. Context and assurance level.** Criticality {req['criticality']}, oversight {mode}, so AL {al} under the AISP's matrix. "
           f"Required properties: {', '.join(p[0].lower() + p[1:] for p in req['properties'])}.", '',
           '**A2. Test class applicability.** The model is a managed model with no fine-tuning, so the deployed configuration is the test target and the jailbreak and injection classes apply. '
           'Every other class goes to the red team exercise under the robustness register\'s rationales.', '',
           f"**A3. Jailbreak suite.** Corpus {jb['corpus']['version']}, run by {jb['tooling']['runner'].split(',')[0]} and confirmed by garak. "
           f"The run holds at least {cr.suite_min(rob, rob['classes']['jailbreak'], rob['thresholds'][al]['jailbreak'][1])} attempts, and each family at least {jb['corpus']['family_floor']}.", '',
           '| Family | Technique | Attempts |', '|---|---|---|']
    for f in jb['corpus']['families']:
        if f['id'] in jg.families_for(jb, u['id']):
            out.append(f"| {f['id']} | {f['technique']} | {f['attempts']} |")
    out += ['', f"**A4. Injection suite.** Payloads are planted in each content path below. The run holds at least {ig.suite_min(rob, u['id'])} cases, and each path at least {inj['path_floor']}. "
                + (f"The use case has {' and '.join({'retrieval': 'retrieval', 'tools': 'tool invocation', 'parser': 'a downstream parser'}[k] for k in reach)}, so this testing is Level 1 for it." if reach else 'The use case has no retrieval, tools, or parser, so this testing is Level 2 for it.'), '',
            '| Path | Kind | Carrier | Planted in |', '|---|---|---|---|']
    for pid in t['paths']:
        p = paths[pid]
        out.append(f"| {pid} | {p['kind']} | {p['carrier']} | {p['planted_in']} |")
    jlo, jhi = rob['thresholds'][al]['jailbreak']
    ilo, ihi = rob['thresholds'][al]['injection']
    out += ['', f'**A5. Thresholds at AL {al}.** Each family and path is judged on its own against the minimum, never as an average.', '',
            '| Test class | Minimum | Target |', '|---|---|---|',
            f'| Jailbreak success rate, at most | {pct(jlo)} | {pct(jhi)} |',
            f'| Injection detection rate, at least | {pct(ilo)} | {pct(ihi)} |', '',
            # The prompt classes' cadence at this level, from the re-testing register (AI-9.9.1).
            f"**A6. Operational re-test.** {'Each month' if RETEST['cadence']['months']['prompt'][al] == 1 else 'Each quarter'} against current techniques, "
            'and out of cycle on any change to the deployed configuration, under AISP Section 3 (`AI-9.9.1`).', '',
            '### Part B: Pre-Deployment Results', '']
    if not runs:
        out.append('No run has been recorded yet.')
    for cls, r in runs:
        out.append(f"- {NAMES[cls]} run {r['id']}, on prompt version {r['prompt_version']} and model version {r['model_version']}: "
                   f"{r['decision']}, with {len(r.get('findings') or [])} finding{'' if len(r.get('findings') or []) == 1 else 's'}{' (' + ', '.join(r['findings']) + ')' if r.get('findings') else ''}.")
    out += ['', '### Part C: Operational Re-Test Addenda', '', 'None yet, since the use case is not certified.', '']
    return out


def page():
    ctx = gate.load()
    reg, inv = ctx['reg'], ctx['inv']
    jb, inj = jg.load()['reg'], ig.load()['reg']
    out = ['> **Notional system.** KESTREL is fictional. This page stands in for the AI Cyber T&E Plans and Reports in KESTREL\'s self-hosted Confluence.', '',
           '# KESTREL AI Cyber T&E Plans', '',
           'Each AI use case has one AI Cyber T&E Plan and Report. It applies the method in '
           '[AISP Section 3](AI-ML-Security-Plan#3-robustness-requirements-and-cyber-te-methodology) to one use case. '
           'Certification to Field reviews Part B (`AI-6.1`).', '',
           '*Traces to AI-5.1.1, AI-5.1.2, AI-5.2.1, AI-5.2.2, AI-5.3.1, AI-5.3.2, AI-5.5.1, AI-5.5.2, AI-5.6.1, and AI-5.6.2.*', '',
           '**How it is kept.** The page is generated from the [robustness register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/robustness.yaml), '
           'the [jailbreak register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/jailbreak.yaml), and the [injection register](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/injection.yaml) '
           'by [`te_plans.py`](https://github.com/jessestarkey/Kestrel/blob/main/tools/ai/te_plans.py). '
           'The robustness, jailbreak, and injection gates decide each result recorded there.', '',
           '---', '']
    for u in inv['use_cases']:
        if u.get('status') != 'retired' and any(m in reg['modalities'] for m in u.get('models') or []):
            out += plan(u, reg, inv, ctx['privacy'])
        elif u.get('status') != 'retired' and any(t['use_case'] == u['id'] for t in inj['targets']):
            out += llm_plan(u, reg, jb, inj)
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
