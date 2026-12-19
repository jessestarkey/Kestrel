"""Check the training pipeline abuse case register. AI-4.11.1 and AI-4.11.2.

The rules, from AISP Section 4:
  (1) Every case traces to a modeled threat model in the register, and to a risk ID in
      that model's gate snapshot, so each case answers a reviewed finding.
  (2) Every case states its attacker position, its action, and its failure condition,
      and names the SABER outcomes or activities whose controls it tests.
  (3) AISP Section 4's training pipeline table holds exactly the register's cases, row
      for row, matched by content.
  (4) The set runs in ML Dev/Test twice a year. Each execution is dated no later than
      the clock, names who ran it, gives every case a result of passed or failed, and
      names a finding for each failure. Once the set has run, the latest execution is
      no more than 184 days old.

Run from the repository root:
  python tools/ai/check_abuse_cases.py [abuse-cases.yaml [AISP.md [threat-models-dir]]]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CADENCE_DAYS = 184
TABLE_HEAD = '| Attacker position | Action attempted | Failure |'


def table(aisp):
    """The training pipeline table's rows, as (position, action, failure) triples."""
    text = aisp.replace('\r\n', '\n')
    if TABLE_HEAD not in text:
        return None
    body = text.split(TABLE_HEAD, 1)[1].split('\n\n', 1)[0].strip().split('\n')[1:]
    return [tuple(c.strip() for c in line.strip().strip('|').split('|')) for line in body if line.startswith('|')]


def check(reg, aisp, models, ids, clock):
    """models maps a register ID to its entry and its gate snapshot's risk IDs."""
    errors = []
    cases = reg.get('cases') or []
    if reg.get('environment') != 'ML Dev/Test':
        errors.append('(4) the abuse cases run in ML Dev/Test only')
    if reg.get('cadence') != 'Periodic (Semi-Annual)':
        errors.append('(4) the set runs twice a year')
    seen = set()
    for c in cases:
        cid = c.get('id', '?')
        if cid in seen:
            errors.append(f'(2) {cid} is listed twice')
        seen.add(cid)
        # (1) Traced to a reviewed finding.
        t = c.get('traces') or {}
        m = models.get(t.get('register'))
        if not m:
            errors.append(f"(1) {cid} traces to {t.get('register')}, which is not a modeled threat model")
        elif t.get('risk') not in m:
            errors.append(f"(1) {cid} traces to {t.get('risk')}, which {t.get('register')}'s gate snapshot does not hold")
        # (2) Complete.
        for f in ('position', 'action', 'failure'):
            if not str(c.get(f) or '').strip():
                errors.append(f'(2) {cid} has no {f}')
        if not c.get('controls'):
            errors.append(f'(2) {cid} names no outcome or activity it tests')
        for x in c.get('controls') or []:
            if x not in ids:
                errors.append(f'(2) {cid} names {x}, which is not a SABER outcome or activity')
    # (3) The plan's table.
    rows = table(aisp)
    if rows is None:
        errors.append("(3) AISP Section 4 has no training pipeline abuse table")
    else:
        want = [(c.get('position'), c.get('action'), c.get('failure')) for c in cases]
        for r in rows:
            if r not in want:
                errors.append(f'(3) the AISP table row "{r[0]}" matches no case in the register')
        for c, w in zip(cases, want):
            if w not in rows:
                errors.append(f"(3) {c.get('id')} is not in the AISP table")
    # (4) Executions.
    last = None
    for e in reg.get('executions') or []:
        d = e.get('date')
        d = d if isinstance(d, datetime.date) else datetime.date.fromisoformat(str(d))
        if d > clock:
            errors.append(f'(4) the execution of {d} is after the clock')
        if not e.get('ran_by'):
            errors.append(f'(4) the execution of {d} names no one who ran it')
        results = e.get('results') or {}
        for c in cases:
            r = results.get(c['id'])
            if r not in ('passed', 'failed'):
                errors.append(f"(4) the execution of {d} gives {c['id']} no result")
            elif r == 'failed' and not (e.get('findings') or {}).get(c['id']):
                errors.append(f"(4) the execution of {d} names no finding for {c['id']}'s failure")
        last = max(last, d) if last else d
    if last and (clock - last).days > CADENCE_DAYS:
        errors.append(f'(4) the abuse cases last ran on {last}, more than six months ago')
    return errors


def load_models(tm_dir):
    reg = yaml.safe_load(open(os.path.join(tm_dir, 'register.yaml'), encoding='utf-8'))
    out = {}
    for m in reg.get('models') or []:
        snap = (m.get('gate') or {}).get('snapshot')
        if m.get('status') == 'modeled' and snap:
            risks = json.load(open(os.path.join(tm_dir, snap), encoding='utf-8')).get('risks') or []
            out[m['id']] = {r['id'] for r in risks}
    return out


def saber_ids():
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    ids = set()
    for k in ('outcomes', 'activities'):
        v = deps.get(k) or {}
        ids |= set(v) if isinstance(v, dict) else {x if isinstance(x, str) else x.get('id') for x in v}
    return ids


def main(argv):
    args = argv + [None] * (3 - len(argv))
    reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'abuse-cases.yaml'), encoding='utf-8'))
    aisp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = check(reg, aisp, load_models(args[2] or os.path.join(ROOT, 'threat-models')), saber_ids(), clock)
    if errors:
        print('The training pipeline abuse cases have problems:', *errors, sep='\n  ', file=sys.stderr)
        return 1
    print(f"{len(reg['cases'])} training pipeline abuse cases, each traced to a reviewed finding and in the AISP, "
          f"{len(reg.get('executions') or [])} executions")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
