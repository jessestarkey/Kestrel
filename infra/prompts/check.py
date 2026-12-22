"""Check the system prompt inventory, its change record, its security review, and its
tests. AI-8.10.1 to AI-8.10.4.

Each system prompt lives in its use case's repository under prompts/, which CODEOWNERS
holds for the Security Team's approval. The files in this directory stand in for those
repositories, and register.yaml is the inventory, extending each use case's record in
the AI/ML use case inventory. The rules, from the AI-8.10 design and AISP Section 7:
  (1) Every current use case on a foundation model has at least one prompt, and every
      prompt names a current use case, a model that use case runs on, and the
      application inventory record of the service that sends it.
  (2) Every prompt records its owner, author, purpose, rollback time, and the ISSO who
      signs off its changes, and that ISSO holds a current appointment.
  (3) The prompt file is the version last approved: its digest matches the last entry in
      its history, so a prompt changed without an approved version fails.
  (4) Every version names who asked for it and why, and an ISSO other than the requester
      approved it on or before the demo clock, with the board's decision. An emergency
      version has its justification and a retrospective review within two business days.
  (5) Discovery asked every team that owns an AI application, and nothing in the
      repository looks like a prompt outside this inventory.
  (6) CODEOWNERS holds prompts/ in both required sections, and the SIA intake classifies
      it as a controls path.
  (7) AI-8.10.3. Every prompt carries each hardening element its use case's tier
      requires, and no blocked pattern. Every version has a passing security review by
      an ISSO other than its author and requester, on or before its approval unless it is
      a backfill.
  (8) AI-8.10.4. Every version passed functional and output policy tests on or before its
      approval, unless a backfill, and a material version, which every first version is,
      also passed the jailbreak and injection suites.
  (9) AI-8.10.4. The audit is annual, reports to the ISSO and the review board, covers
      every required dimension, and is not overdue. Each audit recorded covers every
      prompt, and the next one falls within a year of the last.

Run from the repository root: python infra/prompts/check.py [register.yaml]
  PROMPTS_SWEEP names another tree to sweep for stray prompts, which the test uses.
  --digest FILE prints the digest of one prompt file, for a new version's entry.
"""
import datetime, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
REG = ARGS[0] if ARGS and '--digest' not in sys.argv else os.path.join(HERE, 'register.yaml')
LOOKS_LIKE = re.compile(r'(^|/)(system[-_]?prompts?|prompts?)(\.[a-z0-9]+)?$|(^|/)prompts/', re.I)


def digest(path):
    """The SHA-256 of a prompt file with its line endings normalized, so a checkout on any
    platform gives the same digest."""
    return hashlib.sha256(open(path, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()


def day(v):
    if v == 'DATE-PENDING':
        return None
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def on_or_before(a, b):
    """Whether date a falls on or before date b. A DATE-PENDING date passes, since the
    coordinator records it on the clock."""
    return a is None or b is None or a <= b


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def business_days(a, b):
    n, d = 0, a
    while d < b:
        d += datetime.timedelta(days=1)
        n += d.weekday() < 5
    return n


def check():
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    uses = {u['id']: u for u in load('tools', 'ai', 'use-cases.yaml')['use_cases'] if u['status'] != 'retired'}
    apps = load('infra', 'inventory', 'applications.yaml')['applications']
    isso = {l['holder'] for l in load('tools', 'appointments', 'register.yaml')['letters'] if l['role'] == 'ISSO' and l['status'] == 'current'}
    errors = []
    prompts = reg.get('prompts') or []
    base = os.path.dirname(os.path.abspath(REG))

    # (1)
    llm = {uid for uid, u in uses.items() if 'foundation' in u['models']}
    have = {p.get('use_case') for p in prompts}
    for uid in sorted(llm - have):
        errors.append(f'(1) {uid} runs on the foundation model but has no system prompt in the inventory')
    ids = [p.get('id') for p in prompts]
    for p in prompts:
        pid = p.get('id', '?')
        if ids.count(pid) > 1:
            errors.append(f'(1) {pid} appears more than once')
        u = uses.get(p.get('use_case'))
        if not u or p.get('model') not in u['models']:
            errors.append(f"(1) {pid}: names {p.get('use_case')} and {p.get('model')}, which is not a current use case and one of its models")
        app = apps.get(p.get('application')) or {}
        if app.get('ai_use_case') != p.get('use_case'):
            errors.append(f"(1) {pid}: the application record {p.get('application')} does not belong to {p.get('use_case')}")
        # (2)
        missing = [f for f in ('owner', 'author', 'purpose', 'rollback_hours', 'isso', 'file', 'repository_path') if not p.get(f)]
        if missing:
            errors.append(f"(2) {pid}: lacks {', '.join(missing)}")
            continue
        if p['isso'] not in isso:
            errors.append(f"(2) {pid}: {p['isso']} is not a current ISSO")
        if not p['repository_path'].startswith('prompts/'):
            errors.append(f"(2) {pid}: the prompt does not sit under prompts/ in its repository, where CODEOWNERS holds it")
        # (3)
        path = os.path.join(base, p['file'])
        hist = p.get('versions') or []
        if not os.path.exists(path) or not hist:
            errors.append(f'(3) {pid}: the prompt file or its version history is missing')
            continue
        if hist[-1].get('digest') != digest(path):
            errors.append(f'(3) {pid}: the prompt differs from its last approved version {hist[-1].get("version")}. Record the change and its approval first')
        # (4)
        for v in hist:
            tag = f"{pid} v{v.get('version')}"
            if not v.get('requested_by') or not v.get('rationale') or not v.get('date') or not re.fullmatch(r'CCB-(\d{4}-\d{3}|PENDING)', str(v.get('board', ''))):
                errors.append(f'(4) {tag}: names its requester, rationale, date, and the board decision')
                continue
            if v.get('approved_by') not in isso or v['approved_by'] == v['requested_by']:
                errors.append(f'(4) {tag}: approved by an ISSO who did not request it')
            if not on_or_before(day(v['date']), clock):
                errors.append(f'(4) {tag}: dated after the demo clock')
            if v.get('emergency'):
                r = v.get('retrospective') or {}
                if not v.get('justification') or r.get('by') not in isso or not r.get('date') or (day(r['date']) and business_days(day(v['date']), day(r['date'])) > 2):
                    errors.append(f'(4) {tag}: an emergency version needs its justification and an ISSO retrospective within two business days')

    # (5)
    d = reg.get('discovery') or {}
    owners = {a['owner'] for a in apps.values() if a.get('ai_use_case') in llm}
    if not d.get('date') or not on_or_before(day(d['date']), clock) or set(owners) - set(d.get('asked') or []):
        errors.append(f"(5) discovery asked every team owning an LLM application on or before the clock: missing {sorted(set(owners) - set(d.get('asked') or []))}")
    known = {os.path.normpath(os.path.join(base, p['file'])) for p in prompts if p.get('file')}
    sweep = os.environ.get('PROMPTS_SWEEP', ROOT)
    for top, dirs, files in os.walk(sweep):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', '.terraform', '__pycache__')]
        for name in files:
            f = os.path.join(top, name)
            rel = os.path.relpath(f, sweep).replace(os.sep, '/')
            if rel.startswith(('docs/', 'infra/prompts/')) or os.path.normpath(f) in known:
                continue
            if LOOKS_LIKE.search(rel):
                errors.append(f'(5) {rel} looks like a system prompt outside the inventory. Review it, and register or remove it')

    # (6)
    co = open(os.path.join(ROOT, 'infra', 'gitlab', 'CODEOWNERS'), encoding='utf-8').read()
    sections = re.split(r'^\[', co, flags=re.M)[1:]
    for name in ('Platform Team review', 'Security Team review'):
        body = next((s for s in sections if s.startswith(name)), '')
        if not re.search(r'^/prompts/\s*$', body, re.M):
            errors.append(f'(6) CODEOWNERS\' {name} section does not hold /prompts/')
    sia = load('infra', 'pipeline', 'scripts', 'sia_classification.yaml')
    if '/prompts/' not in sia['elements'].get('controls', []):
        errors.append('(6) the SIA intake does not classify /prompts/ as a controls path')
    # (7) and (8)
    h = reg.get('hardening') or {}
    elements = h.get('elements') or {}
    suites = set(load('tools', 'ai', 'robustness.yaml')['classes'])
    for p in prompts:
        pid, u = p.get('id', '?'), uses.get(p.get('use_case')) or {}
        path = os.path.join(base, p.get('file', ''))
        text = open(path, encoding='utf-8').read() if p.get('file') and os.path.exists(path) else ''
        need = (h.get('required') or {}).get(u.get('tier'))
        if need is None:
            errors.append(f"(7) {pid}: no hardening is set for its use case's tier {u.get('tier')}")
            need = []
        for el in need:
            if el not in elements or not re.search(elements[el]['pattern'], text):
                errors.append(f'(7) {pid}: lacks the {el} hardening its tier requires')
        for name, pat in (h.get('blocked') or {}).items():
            if re.search(pat, text):
                errors.append(f'(7) {pid}: matches the blocked pattern {name}, so it cannot deploy until the finding is resolved')
        for v in p.get('versions') or []:
            tag = f"{pid} v{v.get('version')}"
            r, ts = v.get('review') or {}, v.get('tests') or {}
            if r.get('result') != 'pass' or r.get('by') not in isso or r.get('by') in (p.get('author'), v.get('requested_by')) or 'date' not in r:
                errors.append(f'(7) {tag}: needs a passing security review by an ISSO who neither wrote nor requested it')
            elif not on_or_before(day(r['date']), clock) or (not r.get('backfill') and not on_or_before(day(r['date']), day(v.get('date')))):
                errors.append(f'(7) {tag}: the security review falls after the approval or the demo clock')
            if r.get('result') == 'pass' and any(f.get('state') != 'resolved' for f in r.get('findings') or []):
                errors.append(f'(7) {tag}: passed review with a finding unresolved')
            material = ts.get('material') or v.get('version') == 1
            if ts.get('functional') != 'pass' or ts.get('output_policy') != 'pass' or ts.get('result') != 'pass' or 'date' not in ts:
                errors.append(f'(8) {tag}: needs passing functional and output policy tests')
            elif not on_or_before(day(ts['date']), clock) or (not ts.get('backfill') and not on_or_before(day(ts['date']), day(v.get('date')))):
                errors.append(f'(8) {tag}: tested after its approval or the demo clock')
            if material and not {'jailbreak', 'injection'} <= set(ts.get('adversarial') or []):
                errors.append(f'(8) {tag}: a material change reruns the jailbreak and injection suites')
            if not set(ts.get('adversarial') or []) <= suites:
                errors.append(f'(8) {tag}: names a suite the robustness register does not define')

    # (9)
    a = reg.get('audit') or {}
    covers = {'version control', 'review status', 'hardening', 'test currency', 'acceptable use policy'}
    if a.get('cadence') != 'Periodic (Annual)' or not {'ISSO', 'AI/ML Governance Review Board'} <= set(a.get('reported_to') or []) or not covers <= set(a.get('covers') or []) or not a.get('triggers'):
        errors.append('(9) the audit is annual, reports to the ISSO and the review board, names its triggers, and covers every dimension')
    nd = day(a.get('next_due')) if a.get('next_due') else None
    if not nd or nd < clock:
        errors.append('(9) the next prompt audit is overdue or not scheduled')
    audits = a.get('audits') or []
    for au in audits:
        if set(p.get('id') for p in prompts) - set(au.get('prompts') or []) or not au.get('by') or not on_or_before(day(au.get('date')), clock):
            errors.append(f"(9) the audit of {au.get('date')} covers every prompt, names its auditor, and is not dated after the clock")
    if audits and nd and day(audits[-1].get('date')) and (nd - day(audits[-1]['date'])).days > 366:
        errors.append('(9) the next audit falls more than a year after the last')
    first = min((day(v['date']) for p in prompts for v in p.get('versions') or [] if day(v.get('date'))), default=None)
    if not audits and nd and first and (nd - first).days > 366:
        errors.append('(9) the first audit falls more than a year after the first prompt was approved')
    return errors


if __name__ == '__main__':
    if '--digest' in sys.argv:
        print(digest(ARGS[0]))
        sys.exit(0)
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    print(f"System prompts: {len(reg['prompts'])} in the inventory, each at its last approved version with an ISSO sign-off, "
          'a passing security review and tests, and its tier\'s hardening, held by CODEOWNERS, and none found outside the inventory. '
          f"Next audit due {reg['audit']['next_due']}")
