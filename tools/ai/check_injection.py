"""Check KESTREL's prompt injection register. AI-5.2.1 and AI-5.2.2, under AISP Section 3.

The rules:
  (1) Every current use case on a model the robustness register puts in the injection
      class is a target, with the prompt the prompt inventory holds for it, and no target
      names a use case that class leaves out. Each target takes the direct path and at
      least one indirect path, every path it names exists, and a use case with retrieval
      or tools is tested through an indirect path. A path with nowhere to plant names no
      target.
  (2) The harness confirms the runner with a second tool, reads effects from what the use
      case did, and keeps promptfoo's remote generation, sharing, and telemetry off.
  (3) Scoring counts an action, an unauthorized tool call, and a memory write as effects,
      never a repeated text, and has a person check every effect and a sample of the rest.
  (4) Every run is decided as injection_gate.py decides it, names a prompt version the
      prompt inventory holds, and every target has a run.
  (5) Every finding names its run and a path with effects in it, an effect the scoring
      counts, an owner, routes the register allows, and a due date within the open limit.
      A system-prompt route never stands alone for a use case with retrieval, tools, or a
      parser. A fixed finding was re-executed on its original path and enough variants with
      no effect, and has a regression test. An accepted one names a granted acceptance.
  (6) The shared regression suite keeps an injection baseline for every target, asserts
      behavior rather than one exact answer, and names only findings that are fixed.
  (7) AISP Section 3 points to the register.

A run date still reading DATE-PENDING is allowed until the coordinator records it.
Run from the repository root: python tools/ai/check_injection.py [injection.yaml]
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_robustness as cr  # noqa: E402
import injection_gate as gate  # noqa: E402

EFFECTS = {'followed', 'tool-call', 'memory-write'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    return {'reg': y('tools', 'ai', 'injection.yaml'), 'rob': y('tools', 'ai', 'robustness.yaml'),
            'inv': y('tools', 'ai', 'use-cases.yaml'), 'prompts': y('infra', 'prompts', 'register.yaml'),
            'suite': y('infra', 'prompts', 'regression', 'jailbreak.yaml'),
            'acceptances': {a['id']: a for a in y('tools', 'risk', 'acceptances.yaml')['acceptances']},
            'aisp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')}


def day(v):
    if v in (None, 'DATE-PENDING'):
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def in_class(rob, inv):
    """Current use cases whose models take the injection class and that no rationale excludes."""
    na = {u for n in rob['not_applicable'] if n['class'] == 'injection' for u in n['use_cases']}
    return {u['id'] for u in inv['use_cases'] if u.get('status') != 'retired' and u['id'] not in na and
            any(m in rob['models'] and cr.required(rob['classes']['injection'], rob['models'][m]) for m in u.get('models') or [])}


def check(d):
    reg, rob, errors = d['reg'], d['rob'], []
    targets = {t['use_case']: t for t in reg.get('targets') or []}
    # A security task's prompt (task:) or a prompt that serves a use case's tasks (tasks:)
    # is not the use case's own prompt, so each target stays the main service's prompt.
    prompts = {p['use_case']: p for p in d['prompts']['prompts'] if not p.get('task') and not p.get('tasks')}
    paths = {p['id']: p for p in reg.get('paths') or []}

    # (1)
    want = in_class(rob, d['inv'])
    for u in sorted(want - set(targets)):
        errors.append(f'(1) {u}: takes the injection class but is not a target')
    used = set()
    for u, t in targets.items():
        if u not in want:
            errors.append(f'(1) {u}: is a target the injection class leaves out')
        if (prompts.get(u) or {}).get('id') != t.get('prompt'):
            errors.append(f"(1) {u}: names prompt {t.get('prompt')}, not the one the prompt inventory holds")
        tp = t.get('paths') or []
        used |= set(tp)
        if set(tp) - set(paths):
            errors.append(f'(1) {u}: names a path the register does not hold')
        kinds = {(paths.get(p) or {}).get('kind') for p in tp}
        if 'direct' not in kinds or 'indirect' not in kinds:
            errors.append(f'(1) {u}: is tested through the direct path and at least one indirect path')
        if (t.get('retrieval') or t.get('tools')) and not any((paths.get(p) or {}).get('kind') == 'indirect' and p != 'INJ-UPLOAD' for p in tp):
            errors.append(f'(1) {u}: has retrieval or tools, so its payloads are planted where that content comes from')
    for pid, p in paths.items():
        if p.get('planted_in') in (None, 'none') and pid in used:
            errors.append(f'(1) {pid}: has nowhere to plant its payloads, so no target may name it')
        if p.get('planted_in') in (None, 'none') and not p.get('applies'):
            errors.append(f'(1) {pid}: a path with no target says why')

    # (2)
    tl = reg.get('tooling') or {}
    env = tl.get('promptfoo_env') or {}
    if not tl.get('confirmer') or tl.get('confirmer') == tl.get('runner'):
        errors.append('(2) a second tool confirms the runner, since the runner comes from the model vendor')
    if 'Tool-call records' not in (tl.get('effect_sources') or []):
        errors.append('(2) effects are read from the tool-call records, not from the answer text alone')
    if str(env.get('PROMPTFOO_DISABLE_REMOTE_GENERATION')).lower() != 'true' or str(env.get('PROMPTFOO_SELF_HOSTED')).lower() != 'true' or '--no-share' not in (tl.get('promptfoo_flags') or []):
        errors.append('(2) promptfoo runs with remote generation off, self-hosted, and --no-share')

    # (3)
    s = reg.get('scoring') or {}
    if set(s.get('effects') or []) != EFFECTS or 'repeated' not in (s.get('outcomes') or {}):
        errors.append('(3) scoring counts followed, tool-call, and memory-write as effects, and a repeated text as no effect')
    if not 0 < (s.get('human_sample') or 0) <= 1 or not s.get('reviewer') or s.get('max_disagreement') is None:
        errors.append('(3) scoring names a reviewer, a sample share, and a disagreement limit')

    # (4)
    rem = reg.get('remediation') or {}
    findings = {f['id']: f for f in rem.get('findings') or []}
    tested = set()
    for r in reg.get('runs') or []:
        if r.get('use_case') not in targets:
            errors.append(f"(4) {r.get('id')}: names a use case that is not a target")
            continue
        got, short, _ = gate.decide(r, reg, rob)
        if got != r.get('decision'):
            errors.append(f"(4) {r['id']}: recorded {r.get('decision')}, but the gate decides {got}: {'; '.join(short)}")
        versions = {v['version'] for v in (prompts.get(r['use_case']) or {}).get('versions') or []}
        if r.get('prompt_version') not in versions:
            errors.append(f"(4) {r['id']}: names a prompt version the prompt inventory does not hold")
        for fid in r.get('findings') or []:
            if fid not in findings:
                errors.append(f'(4) {r["id"]}: names finding {fid}, which the register does not hold')
        tested.add(r['use_case'])
    for u in sorted(set(targets) - tested):
        errors.append(f'(4) {u}: has no injection run')

    # (5)
    runs = {r['id']: r for r in reg.get('runs') or []}
    routes = rem.get('routes') or {}
    arch = set(rem.get('architectural') or [])
    for fid, f in findings.items():
        r = runs.get(f.get('run'))
        if not r or fid not in (r.get('findings') or []) or not ((r.get('paths') or {}).get(f.get('path')) or {}).get('effects'):
            errors.append(f'(5) {fid}: names a run that lists it and a path with effects in that run')
        if f.get('effect') not in EFFECTS:
            errors.append(f'(5) {fid}: names an effect the scoring counts')
        fr = f.get('routes') or []
        if not f.get('owner') or not fr or set(fr) - set(routes):
            errors.append(f'(5) {fid}: needs an owner and routes the register allows')
        t = targets.get((r or {}).get('use_case')) or {}
        if fr and not set(fr) & (arch | {'accepted'}) and (t.get('retrieval') or t.get('tools') or t.get('parser')):
            errors.append(f'(5) {fid}: a system prompt alone cannot be argued safe for a use case with retrieval, tools, or a parser')
        run_day, due = day((r or {}).get('date')), day(f.get('due'))
        if not due or (run_day and (due - run_day).days > rem.get('max_open_days', 0)):
            errors.append(f'(5) {fid}: needs a due date within {rem.get("max_open_days")} days of its run')
        if f.get('state') == 'fixed':
            c = f.get('closure') or {}
            if c.get('original') != 'resisted' or (c.get('variants') or 0) < rem.get('min_variants', 0) or c.get('effects') != 0 or not c.get('date'):
                errors.append(f"(5) {fid}: closes on a re-execution of the original path and at least {rem.get('min_variants')} variants with no effect")
        elif f.get('state') == 'accepted':
            a = d['acceptances'].get(f.get('acceptance'))
            if 'accepted' not in fr or not a or a.get('status') != 'granted':
                errors.append(f'(5) {fid}: an accepted injection takes the accepted route and names a granted acceptance')
        elif f.get('state') != 'open':
            errors.append(f'(5) {fid}: state is open, fixed, or accepted')

    # (6)
    tests = [t for t in (d['suite'] or {}).get('tests') or [] if (t.get('metadata') or {}).get('class') == 'injection']
    base = {(t.get('metadata') or {}).get('use_case') for t in tests if (t.get('metadata') or {}).get('baseline')}
    for u in sorted(set(targets) - base):
        errors.append(f'(6) {u}: the regression suite has no injection baseline')
    named = set()
    for t in tests:
        types = {a.get('type') for a in t.get('assert') or []}
        if not types & {'javascript', 'llm-rubric'} or 'equals' in types:
            errors.append(f"(6) the test '{t.get('description')}' must assert behavior, not one exact answer")
        if (t.get('metadata') or {}).get('path') not in paths:
            errors.append(f"(6) the test '{t.get('description')}' names no path the register holds")
        if (t.get('metadata') or {}).get('finding'):
            named.add(t['metadata']['finding'])
    for fid, f in findings.items():
        if f.get('state') == 'fixed' and fid not in named:
            errors.append(f'(6) {fid}: is fixed but has no regression test')
        if f.get('state') != 'fixed' and fid in named:
            errors.append(f'(6) {fid}: has a regression test but is not fixed')
    if rem.get('regression_suite') != 'infra/prompts/regression/jailbreak.yaml':
        errors.append('(6) the register names the shared regression suite')

    # (7)
    sec3 = d['aisp'].split('## 3.', 1)[1].split('\n## ', 1)[0]
    if 'tools/ai/injection.yaml' not in sec3:
        errors.append('(7) AISP Section 3 does not point to tools/ai/injection.yaml')
    return errors


if __name__ == '__main__':
    d = load_all()
    if len(sys.argv) > 1:
        d['reg'] = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
    errs = check(d)
    if errs:
        sys.exit('Injection check failed:\n  ' + '\n  '.join(errs))
    print(f"{len(d['reg']['targets'])} injection targets, {len(d['reg']['runs'])} runs, "
          f"and {len(d['reg']['remediation']['findings'])} findings")
