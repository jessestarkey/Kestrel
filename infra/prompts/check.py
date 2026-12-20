"""Check the system prompt inventory and its change record. AI-8.10.1 and AI-8.10.2.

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
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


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
            if day(v['date']) > clock:
                errors.append(f'(4) {tag}: dated after the demo clock')
            if v.get('emergency'):
                r = v.get('retrospective') or {}
                if not v.get('justification') or r.get('by') not in isso or not r.get('date') or business_days(day(v['date']), day(r['date'])) > 2:
                    errors.append(f'(4) {tag}: an emergency version needs its justification and an ISSO retrospective within two business days')

    # (5)
    d = reg.get('discovery') or {}
    owners = {a['owner'] for a in apps.values() if a.get('ai_use_case') in llm}
    if not d.get('date') or day(d['date']) > clock or set(owners) - set(d.get('asked') or []):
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
          'held by CODEOWNERS, and none found outside the inventory')
