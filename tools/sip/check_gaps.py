"""Check KESTREL's application security capability gaps. AP-1.1.1 to AP-1.1.4.

The rules:
  (1) Every Application outcome in the SIP but this one is assessed. One whose SIP team is
      the mission teams or the owning teams is assessed for each of those teams, and any
      other is assessed once.
  (2) An outcome assessed operating has every activity due by the assessment's phase
      Done on the board. One assessed scheduled has no activity due by then. The
      assessment's phase is no later than the demo clock's.
  (3) Every partial or absent assessment has exactly one gap, and every gap answers one.
      Each gap names one missing capability, a known team as owner, the outcome's Security
      Impact in the SADD, and a target no earlier than the end of the assessment's phase.
  (4) Ranks run from 1 without a break. A gap whose outcome depends on another gap's
      outcome in the SIP ranks after it and is due no earlier. Otherwise a higher impact
      ranks first.
  (5) Every gap gives its staffing, tooling, licensing, and costs. The budget line is
      discrete, names its submission and owner, and totals the gaps' costs.
  (6) The SIP's AP-1.1 record carries every gap, and the ASP's Purpose and Scope points
      to the register.

Run from the repository root: python tools/sip/check_gaps.py [capability-gaps.yaml] [asp-page] [sip-page]
"""
import datetime, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
IMPACT = {'Low': 1, 'Moderate': 2, 'High': 3}
STATES = ('operating', 'partial', 'absent', 'scheduled')


def team_scope(team, teams):
    """The teams that practise an outcome on their own, from its SIP team, or None for a shared one."""
    if 'Mission teams and ML Team' in team:
        return {'mt1', 'mt2', 'ml'}
    if team.startswith('Mission teams'):
        return {'mt1', 'mt2'}
    if 'each owning team' in team or 'the owning teams' in team:
        return set(teams)
    return None


def check(reg, asp, sip):
    errors = []
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    board = json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status']
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    sadd = open(os.path.join(ROOT, 'docs', '03-sadd', '05-application.md'), encoding='utf-8').read()
    impacts = dict(re.findall(r'^### (AP-[\d.]+):.*?\*\*Security Impact:\*\* (\w+)', sadd, re.S | re.M))
    outcomes = {o['id']: o for o in deps['outcomes'] if o['fa'] == 'AP' and o['id'] != 'AP-1.1'}
    phases = {int(k): v for k, v in deps['phases'].items()}
    clock_phase = max(p for p, v in phases.items() if v['start'] <= clock.isoformat())
    teams = reg.get('teams') or {}
    a = reg.get('assessment') or {}
    phase = a.get('phase')
    if phase not in phases or phase > clock_phase or not a.get('by') or not a.get('date'):
        errors.append(f'assessment: names who assessed, when, and a phase no later than the clock\'s, Phase {clock_phase}')
        phase = clock_phase
    end = datetime.date.fromisoformat(phases[phase]['end'])

    # (1) and (2) The assessment.
    states = a.get('outcomes') or {}
    need = []  # (outcome, team) pairs that need a gap
    for oid, o in outcomes.items():
        st = states.get(oid)
        scope = team_scope(o['team'], teams)
        if st is None:
            errors.append(f'{oid}: is not assessed')
            continue
        if scope and (not isinstance(st, dict) or set(st) != scope):
            errors.append(f"{oid}: its SIP team is {o['team']}, so it is assessed for {sorted(scope)}")
            continue
        if not scope and not isinstance(st, str):
            errors.append(f'{oid}: is one shared service, so it is assessed once')
            continue
        acts = {k: v['phase'] for k, v in deps['activities'].items() if k.startswith(oid + '.')}
        due = [k for k, p in acts.items() if p <= phase]
        for team, s in (st.items() if isinstance(st, dict) else [('program', st)]):
            if s not in STATES:
                errors.append(f'{oid} ({team}): state must be one of {STATES}')
            elif s == 'operating' and any(board.get(k) != 'Done' for k in due):
                errors.append(f'{oid} ({team}): assessed operating, but {[k for k in due if board.get(k) != "Done"]} are not Done')
            elif s == 'scheduled' and due:
                errors.append(f'{oid} ({team}): assessed scheduled, but {due} are due by Phase {phase}')
            elif s in ('partial', 'absent'):
                need.append((oid, team))
    for oid in states:
        if oid not in outcomes:
            errors.append(f'{oid}: is not an Application outcome in the SIP')

    # (3) Gaps.
    gaps = reg.get('gaps') or []
    gids = [g.get('id') for g in gaps]
    if len(set(gids)) != len(gids):
        errors.append('gap IDs must be unique')
    have = [(g.get('outcome'), g.get('team')) for g in gaps]
    for pair in need:
        if have.count(pair) != 1:
            errors.append(f'{pair[0]} ({pair[1]}): assessed short, so it needs exactly one gap')
    owners = set(teams.values()) | {'Security Team (ISSM)', 'Security Team', 'Program Office (PMO ISSE)'}
    for g in gaps:
        gid = g.get('id', '?')
        if (g.get('outcome'), g.get('team')) not in need:
            errors.append(f'{gid}: answers no partial or absent assessment')
        # A sweeping judgment such as "immature" cannot be sequenced, costed, or closed.
        if not g.get('gap') or len(str(g['gap'])) > 200 or re.search(r'\b(immature|weak|lacking maturity)\b', str(g['gap']), re.I):
            errors.append(f'{gid}: names one missing capability, in at most 200 characters')
        if g.get('owner') not in owners:
            errors.append(f"{gid}: owner {g.get('owner')} is not a known team")
        if g.get('impact') != impacts.get(g.get('outcome')):
            errors.append(f"{gid}: impact must be the SADD's {impacts.get(g.get('outcome'))} for {g.get('outcome')}")
        t = g.get('target')
        if not isinstance(t, datetime.date) or t <= end:
            errors.append(f'{gid}: target must fall after Phase {phase} ends, on {end}')

    # (4) The roadmap.
    ranked = sorted(gaps, key=lambda g: g.get('rank') or 0)
    if [g.get('rank') for g in ranked] != list(range(1, len(gaps) + 1)):
        errors.append('gaps: ranks run from 1 without a break')
    by_outcome = {}
    for g in gaps:
        by_outcome.setdefault(g.get('outcome'), []).append(g)
    for g in gaps:
        o = outcomes.get(g.get('outcome'))
        for d in (o or {}).get('deps') or []:
            for h in by_outcome.get(d, []):
                if (h.get('rank') or 0) >= (g.get('rank') or 0) or not isinstance(h.get('target'), datetime.date) \
                        or not isinstance(g.get('target'), datetime.date) or h['target'] > g['target']:
                    errors.append(f"{g.get('id')}: depends on {h.get('id')}'s {d}, so it ranks after it and is due no earlier")
    for x, y in zip(ranked, ranked[1:]):
        forced = any(d == x.get('outcome') for d in (outcomes.get(y.get('outcome')) or {}).get('deps') or [])
        if IMPACT.get(x.get('impact'), 0) < IMPACT.get(y.get('impact'), 0) and not forced:
            errors.append(f"{x.get('id')}: ranks above {y.get('id')}, whose impact is higher")

    # (5) Resourcing and the budget line.
    total = {'one_time_k': 0, 'recurring_k': 0}
    for g in gaps:
        r = g.get('resourcing') or {}
        for k in ('staff', 'tooling', 'licensing'):
            if not r.get(k):
                errors.append(f"{g.get('id')}: resourcing names its {k}, or None")
        for k in total:
            if not isinstance(r.get(k), int) or r[k] < 0:
                errors.append(f"{g.get('id')}: resourcing gives {k} in thousands of dollars")
            else:
                total[k] += r[k]
        if not isinstance(r.get('staff_fte'), (int, float)) or r['staff_fte'] < 0:
            errors.append(f"{g.get('id')}: resourcing gives its staffing as a share of positions")
    b = reg.get('budget') or {}
    if b.get('discrete') is not True or not b.get('line') or not b.get('submission') or not b.get('owner'):
        errors.append('budget: a discrete line item names its submission and owner')
    for k, v in total.items():
        if b.get(k) != v:
            errors.append(f'budget: {k} is {b.get(k)}, but the gaps total {v}')

    # (6) The SIP and the ASP.
    rec = re.search(r'^### AP-1\.1: .*?(?=^### )', sip, re.S | re.M)
    rec = rec.group(0) if rec else ''
    for g in gaps:
        if f"| {g.get('id')} |" not in rec:
            errors.append(f"{g.get('id')}: the SIP's AP-1.1 record does not carry it, so rebuild the SIP")
    scope = re.search(r'^## Purpose and Scope.*?(?=^## )', asp, re.S | re.M)
    if not scope or '**Capability gaps.**' not in scope.group(0) or 'capability-gaps.yaml' not in scope.group(0):
        errors.append("the ASP's Purpose and Scope must point to the capability gap register")
    return errors


if __name__ == '__main__':
    args = sys.argv[1:] + [None] * 3
    reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'capability-gaps.yaml'), encoding='utf-8'))
    asp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
    sip = open(args[2] or os.path.join(ROOT, 'docs', '04-sip', '05-application.md'), encoding='utf-8').read().replace('\r\n', '\n')
    errs = check(reg, asp, sip)
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    print(f"{len(reg['assessment']['outcomes'])} Application outcomes assessed, {len(reg['gaps'])} gaps ranked and resourced, "
          f"and a discrete budget line of {reg['budget']['one_time_k']}K one-time and {reg['budget']['recurring_k']}K a year.")
