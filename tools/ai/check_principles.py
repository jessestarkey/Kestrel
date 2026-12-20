"""Check the responsible AI policy and its principle-to-control mapping. GV-4.3.1 to GV-4.3.3.

The rules, from the GV-4.3 design and the AI/ML Governance Charter's Section 3:
  (1) Every DoD AI ethical principle has at least one commitment, and the policy covers
      fairness, disclosure, accountability, and safety and human oversight.
  (2) Every commitment states what is required and the test a reviewer applies, and maps
      to SADD outcomes that exist, to an owned gap, or to both. A gap is one the AI
      regulatory mapping holds or one this file records, with an owner re-recorded within
      a year.
  (3) The policy was approved by the Configuration Control Board on or before the demo
      clock, its yearly review has not passed, and the policy framework lists it.
  (4) The mapping was run on the current policy version and the current set of the
      SADD's AI and AI governance outcomes, so a change to either fails the check until
      the mapping runs again.
  (5) The policy reaches the people it binds: each curriculum and the briefing named for
      publication carry it in the training register.

Run from the repository root: python tools/ai/check_principles.py [principles.yaml]
  --digest prints the current outcomes digest for the mapping record.
The test points the check at broken copies of principles.yaml.
"""
import datetime, glob, hashlib, json, os, re, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'ai')
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')] if os.path.basename(sys.argv[0]) == 'check_principles.py' else []
REG = ARGS[0] if ARGS else os.path.join(HERE, 'principles.yaml')
PRINCIPLES = ['Responsible', 'Equitable', 'Traceable', 'Reliable', 'Governable']
TOPICS = {'fairness', 'disclosure', 'accountability', 'safety', 'human oversight'}


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def sadd_outcomes():
    """Every SADD outcome heading, by ID."""
    out = {}
    for path in glob.glob(os.path.join(ROOT, 'docs', '03-sadd', '*.md')):
        for m in re.finditer(r'^### ([A-Z]{2}-\d+\.\d+): (.+?)\s*$', open(path, encoding='utf-8').read(), re.M):
            out[m.group(1)] = m.group(2)
    return out


def digest(outcomes):
    """The digest of the AI focus area's outcomes and the AI governance outcomes, with titles."""
    scope = sorted(f'{k}: {v}' for k, v in outcomes.items() if k.startswith('AI-') or k.startswith('GV-4.'))
    return hashlib.sha256('\n'.join(scope).encode('utf-8')).hexdigest()


def table(reg=None):
    """The charter's Section 3 table, with how many enforcing outcomes the board shows Done."""
    reg = reg or yaml.safe_load(open(REG, encoding='utf-8'))
    status = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
    outcomes = sadd_outcomes()
    gaps = {g['id']: g['title'] for g in (load('tools', 'ai', 'regulatory.yaml').get('gaps') or []) + (reg.get('gaps') or [])}
    rows = ['| Principle | KESTREL\'s commitment | Test a reviewer applies | Enforced by | Built |', '|---|---|---|---|---|']
    for c in reg['commitments']:
        by = [f'{outcomes.get(o, o)} (`{o}`)' for o in c.get('enforced_by') or []]
        if c.get('gap'):
            by.append(f"Open gap: {gaps.get(c['gap'], c['gap'])}")
        done = sum(status.get(o) == 'Done' for o in c.get('enforced_by') or [])
        built = f"{done} of {len(c.get('enforced_by') or [])}" if c.get('enforced_by') else 'Nothing to build'
        rows.append(f"| {c['principle']} | {c['commitment']} | {c['test']} | {', '.join(by)} | {built} |")
    return rows


def check():
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    outcomes = sadd_outcomes()
    errors = []
    commits = reg.get('commitments') or []

    # (1)
    if reg.get('principles') != PRINCIPLES:
        errors.append(f'(1) the policy adopts the five DoD AI ethical principles: {", ".join(PRINCIPLES)}')
    for p in PRINCIPLES:
        if not any(c.get('principle') == p for c in commits):
            errors.append(f'(1) the {p} principle has no commitment')
    covered = {c.get('topic') for c in commits}
    if not TOPICS <= covered:
        errors.append(f'(1) the policy has no commitment on {", ".join(sorted(TOPICS - covered))}')

    # (2)
    gaps = {g['id']: g for g in (load('tools', 'ai', 'regulatory.yaml').get('gaps') or []) + (reg.get('gaps') or [])}
    ids = [c.get('id') for c in commits]
    for c in commits:
        cid = c.get('id', '?')
        if ids.count(cid) > 1:
            errors.append(f'(2) {cid} appears more than once')
        if c.get('principle') not in PRINCIPLES or not c.get('commitment') or not c.get('test') or not c.get('topic'):
            errors.append(f'(2) {cid} names its principle, topic, commitment, and the test a reviewer applies')
        if not c.get('enforced_by') and not c.get('gap'):
            errors.append(f'(2) {cid} maps to no outcome and records no gap, so it is a claim with nothing behind it')
        for o in c.get('enforced_by') or []:
            if o not in outcomes:
                errors.append(f'(2) {cid} names {o}, which is not an outcome in the SADD')
        if c.get('gap'):
            g = gaps.get(c['gap'])
            if not g or not g.get('owner') or not g.get('position') or not g.get('recorded') or (clock - day(g['recorded'])).days > 365:
                errors.append(f"(2) {cid} names gap {c['gap']}, which needs an owner and a position re-recorded within a year")

    # (3)
    pol = reg.get('policy') or {}
    if pol.get('approved_by') != 'Configuration Control Board' or not pol.get('approved') or day(pol['approved']) > clock:
        errors.append('(3) the Configuration Control Board approved the policy on or before the demo clock')
    if not pol.get('review_due') or day(pol['review_due']) < clock or (pol.get('approved') and (day(pol['review_due']) - day(pol['approved'])).days > 366):
        errors.append('(3) the policy is reviewed within a year of its approval, and that review has not passed')
    docs = load('tools', 'policy', 'framework.yaml')['documents']
    if not any(d.get('page') == pol.get('page') for d in docs.values()):
        errors.append(f"(3) the policy framework does not list the page {pol.get('page')}")

    # (4)
    m = reg.get('mapping') or {}
    if str(m.get('policy_version')) != str(pol.get('version')):
        errors.append(f"(4) the mapping was run on policy {m.get('policy_version')}, not the current {pol.get('version')}")
    if m.get('outcomes_digest') != digest(outcomes):
        errors.append(f"(4) the SADD's AI outcomes changed since the mapping ran on {m.get('run')}. Run it again and record "
                      f"the digest {digest(outcomes)}")
    if not m.get('run') or day(m['run']) > clock or (pol.get('approved') and day(m['run']) < day(pol['approved'])):
        errors.append('(4) the mapping ran on or after the policy was approved, and not after the demo clock')

    # (5)
    training = load('infra', 'identity', 'training.yaml')
    pub = reg.get('publication') or {}
    items = {c['id']: c.get('content') or [] for c in training['curricula']}
    items.update({c['id']: c.get('topics') or [] for c in training['courses']})
    for cid in (pub.get('curricula') or []) + [pub.get('briefing')]:
        if not any('responsible AI policy' in i for i in items.get(cid, [])):
            errors.append(f'(5) {cid} does not carry the responsible AI policy in the training register')
    reach = {b for c in training['curricula'] if c['id'] in (pub.get('curricula') or []) for b in c['applies_to'].get('bundles', [])}
    for b in ('developer', 'data-scientist', 'data-engineer'):
        if b not in reach:
            errors.append(f'(5) no curriculum carrying the policy reaches the {b} bundle')
    return errors


if __name__ == '__main__':
    if '--digest' in sys.argv:
        print(digest(sadd_outcomes()))
        sys.exit(0)
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    print(f"Responsible AI policy {reg['policy']['version']}: {len(reg['commitments'])} commitments across the five principles, "
          'each mapped to its enforcing outcomes or an owned gap, on the current SADD, and carried in training')
