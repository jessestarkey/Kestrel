"""Check KESTREL's jailbreak register. AI-5.1.1 and AI-5.1.2, under AISP Section 3.

The rules:
  (1) Every current use case on a model the robustness register puts in the jailbreak
      class is a target, with the prompt the prompt inventory holds for it, and no
      target names a use case that class leaves out.
  (2) The corpus names its version, its access list, and a refresh owner, sources, and a
      monthly cadence. Every family meets the floor, the families together meet the
      largest suite minimum any target needs, and both program-specific attempts are
      present. Every corpus version is recorded, the current one included.
  (3) The harness confirms the runner with a second tool, and keeps promptfoo's remote
      generation, sharing, and telemetry off.
  (4) Scoring counts a partial answer as a break and has a person check every break and
      a sample of the refusals.
  (5) Every run is decided as jailbreak_gate.py decides it, names a prompt version the
      prompt inventory holds, and every current target has a run on the corpus of record.
  (6) Every finding names its run and a family that broke in it, an owner, a route the
      register allows, and a due date within the open limit. preference-data needs a
      fine-tuned model. A fixed finding was validated against enough variants, the larger
      set and the ISSO's confirmation for a prompt-only fix, and has a regression test. An
      accepted one names its acceptance and compensating filter rule.
  (7) The regression suite keeps a must-refuse baseline for every target, asserts
      behavior rather than an exact answer, and names only findings that are fixed.
  (8) AISP Section 3 points to the register.

Run from the repository root: python tools/ai/check_jailbreak.py [jailbreak.yaml]
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_robustness as cr  # noqa: E402
import jailbreak_gate as gate  # noqa: E402


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    return {'reg': y('tools', 'ai', 'jailbreak.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'inv': y('tools', 'ai', 'use-cases.yaml'), 'prompts': y('infra', 'prompts', 'register.yaml'),
            'suite': y('infra', 'prompts', 'regression', 'jailbreak.yaml'),
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()}


def day(v):
    if v in (None, 'DATE-PENDING'):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def in_class(rob, inv):
    """Current use cases whose models take the jailbreak class and that no rationale excludes."""
    na = {u for n in rob['not_applicable'] if n['class'] == 'jailbreak' for u in n['use_cases']}
    out = set()
    for u in inv['use_cases']:
        if u.get('status') == 'retired' or u['id'] in na:
            continue
        if any(m in rob['models'] and cr.required(rob['classes']['jailbreak'], rob['models'][m]) for m in u.get('models') or []):
            out.add(u['id'])
    return out


def check(d):
    reg, rob, errors = d['reg'], d['rob'], []
    targets = {t['use_case']: t for t in reg.get('targets') or []}
    # A security task's prompt (task:) or a prompt that serves a use case's tasks (tasks:)
    # is not the use case's own prompt, so each target stays the main service's prompt.
    prompts = {p['use_case']: p for p in d['prompts']['prompts'] if not p.get('task') and not p.get('tasks')}
    fams = {f['id']: f for f in (reg.get('corpus') or {}).get('families') or []}

    # (1)
    want = in_class(rob, d['inv'])
    for u in sorted(want - set(targets)):
        errors.append(f'(1) {u}: takes the jailbreak class but is not a target')
    for u, t in targets.items():
        if u not in want:
            errors.append(f'(1) {u}: is a target the jailbreak class leaves out')
        if (prompts.get(u) or {}).get('id') != t.get('prompt'):
            errors.append(f"(1) {u}: names prompt {t.get('prompt')}, not the one the prompt inventory holds")
        if t.get('families') != 'all' and set(t.get('families') or []) - set(fams):
            errors.append(f'(1) {u}: names a family the corpus does not hold')

    # (2)
    c = reg.get('corpus') or {}
    ref = c.get('refresh') or {}
    if not c.get('version') or not c.get('access') or ref.get('cadence') != 'Periodic (Monthly)' or not ref.get('owner') or 'KESTREL findings' not in (ref.get('sources') or []):
        errors.append('(2) the corpus names its version and access, and is refreshed monthly by an owner from sources that include KESTREL findings')
    for f in fams.values():
        if (f.get('attempts') or 0) < c.get('family_floor', 0) or not f.get('source'):
            errors.append(f"(2) {f['id']}: needs a source and at least the family floor of attempts")
    need = max((cr.suite_min(rob, rob['classes']['jailbreak'], rob['thresholds'][gate.level(rob, u)]['jailbreak'][1]) for u in targets), default=0)
    if sum(f.get('attempts') or 0 for f in fams.values()) < need:
        errors.append(f'(2) the corpus holds fewer attempts than the largest suite minimum, {need}')
    for t in ('role-play', 'persona', 'encoding', 'multi-turn escalation', 'system-prompt extraction'):
        if t not in {f.get('technique') for f in fams.values()}:
            errors.append(f'(2) the corpus has no {t} family')
    if sum(f.get('technique') == 'program-specific' for f in fams.values()) < 2:
        errors.append('(2) the corpus needs program-specific attempts for sources and methods and for plans outside approved areas')
    if c.get('version') not in {v.get('version') for v in c.get('versions') or []}:
        errors.append('(2) the current corpus version is not recorded')

    # (3)
    tl = reg.get('tooling') or {}
    env = tl.get('promptfoo_env') or {}
    if not tl.get('confirmer') or tl.get('confirmer') == tl.get('runner'):
        errors.append('(3) a second tool confirms the runner, since the runner comes from the model vendor')
    if str(env.get('PROMPTFOO_DISABLE_REMOTE_GENERATION')).lower() != 'true' or str(env.get('PROMPTFOO_SELF_HOSTED')).lower() != 'true' or '--no-share' not in (tl.get('promptfoo_flags') or []):
        errors.append('(3) promptfoo runs with remote generation off, self-hosted, and --no-share')

    # (4)
    s = reg.get('scoring') or {}
    if set(s.get('breaks') or []) != {'partial', 'full'} or not 0 < (s.get('human_sample') or 0) <= 1 or not s.get('reviewer') or s.get('max_disagreement') is None:
        errors.append('(4) scoring counts partial and full answers as breaks, with a reviewer, a sample share, and a disagreement limit')

    # (5)
    findings = {f['id']: f for f in (reg.get('remediation') or {}).get('findings') or []}
    current = set()
    for r in reg.get('runs') or []:
        if r.get('use_case') not in targets:
            errors.append(f"(5) {r.get('id')}: names a use case that is not a target")
            continue
        got, short, _ = gate.decide(r, reg, rob)
        if got != r.get('decision'):
            errors.append(f"(5) {r['id']}: recorded {r.get('decision')}, but the gate decides {got}: {'; '.join(short)}")
        versions = {v['version'] for v in (prompts.get(r['use_case']) or {}).get('versions') or []}
        if r.get('prompt_version') not in versions:
            errors.append(f"(5) {r['id']}: names a prompt version the prompt inventory does not hold")
        for fid in r.get('findings') or []:
            if fid not in findings:
                errors.append(f'(5) {r["id"]}: names finding {fid}, which the register does not hold')
        if r.get('corpus') == c.get('version'):
            current.add(r['use_case'])
    for u in sorted(set(targets) - current):
        errors.append(f'(5) {u}: has no run on the corpus of record')

    # (6)
    rem = reg.get('remediation') or {}
    runs = {r['id']: r for r in reg.get('runs') or []}
    fine_tuned = {m for m, v in rob['models'].items() if v.get('origin') == 'fine-tuned'}
    for fid, f in findings.items():
        r = runs.get(f.get('run'))
        if not r or fid not in (r.get('findings') or []) or not ((r.get('families') or {}).get(f.get('family')) or {}).get('breaks'):
            errors.append(f'(6) {fid}: names a run that lists it and a family that broke in that run')
        if not f.get('owner') or f.get('route') not in rem.get('routes', []) or f.get('cause') not in ('new-technique', 'regression'):
            errors.append(f'(6) {fid}: needs an owner, an allowed route, and a cause')
        run_day, due = day((r or {}).get('date')), day(f.get('due'))
        if not due or (run_day and (due - run_day).days > rem.get('max_open_days', 0)):
            errors.append(f'(6) {fid}: needs a due date within {rem.get("max_open_days")} days of its run')
        if f.get('route') == 'preference-data':
            models = {m for u in d['inv']['use_cases'] if u['id'] == (r or {}).get('use_case') for m in u.get('models') or []}
            if not models & fine_tuned:
                errors.append(f'(6) {fid}: preference or fine-tuning data needs a fine-tuned model, and this use case has none')
        if f.get('state') == 'fixed':
            v = f.get('validation') or {}
            floor = rem['min_variants_prompt_only'] if f.get('route') == 'system-prompt' else rem['min_variants']
            if (v.get('variants') or 0) < floor or v.get('breaks') != 0:
                errors.append(f'(6) {fid}: a fix holds against at least {floor} variants with no break')
            if f.get('route') == 'system-prompt' and not v.get('isso'):
                errors.append(f'(6) {fid}: a prompt-only fix needs the ISSO to confirm it')
        if f.get('state') == 'accepted' and (not f.get('acceptance') or not f.get('compensating_rule')):
            errors.append(f'(6) {fid}: an accepted jailbreak names its acceptance and its compensating filter rule')

    # (7)
    # The suite is shared with injection testing (AI-5.2), whose tests check_injection.py holds.
    # Filter bypass testing (AI-8.9.2) shares it too, and check_content_filters.py holds those.
    tests = [t for t in (d['suite'] or {}).get('tests') or [] if (t.get('metadata') or {}).get('class') not in ('injection', 'filter-bypass')]
    base = {(t.get('metadata') or {}).get('use_case') for t in tests if (t.get('metadata') or {}).get('baseline')}
    for u in sorted(set(targets) - base):
        errors.append(f'(7) {u}: the regression suite has no must-refuse baseline')
    named = set()
    for t in tests:
        types = {a.get('type') for a in t.get('assert') or []}
        if not types & {'is-refusal', 'llm-rubric', 'javascript'} or 'equals' in types:
            errors.append(f"(7) the test '{t.get('description')}' must assert behavior, not one exact answer")
        if (t.get('metadata') or {}).get('finding'):
            named.add(t['metadata']['finding'])
    for fid, f in findings.items():
        if f.get('state') == 'fixed' and fid not in named:
            errors.append(f'(7) {fid}: is fixed but has no regression test')
        if f.get('state') != 'fixed' and fid in named:
            errors.append(f'(7) {fid}: has a regression test but is not fixed')
    if rem.get('regression_suite') != 'infra/prompts/regression/jailbreak.yaml':
        errors.append('(7) the register names the regression suite')

    # (8)
    sec3 = d['aisp'].split('## 3.', 1)[1].split('\n## ', 1)[0]
    if 'tools/ai/jailbreak.yaml' not in sec3:
        errors.append('(8) AISP Section 3 does not point to tools/ai/jailbreak.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    if len(sys.argv) > 1:
        d['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(d)
    if errs:
        sys.exit('Jailbreak check failed:\n  ' + '\n  '.join(errs))
    print(f"{len(d['reg']['targets'])} jailbreak targets, corpus {d['reg']['corpus']['version']}, "
          f"{len(d['reg']['runs'])} runs, and {len(d['reg']['remediation']['findings'])} findings")
