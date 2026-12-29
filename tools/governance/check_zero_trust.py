"""Check KESTREL's zero trust maturity assessment and roadmap, and write Section 6's tables. GV-1.6.1 to GV-1.6.3.

The rules, from Section 6 of the Governance Program Charter:
  (1) The reference architecture's seven pillars are each listed, every capability is
      numbered under its pillar, and every capability names at least one target outcome.
      Every outcome named is a Protect or Operate outcome in the SADD, since a rating rests
      on implemented outcomes rather than opinion. GV-1.6.1.
  (2) The assessment was run within the last year, in a phase the clock has reached, and
      rates every capability. No rating claims more than the board shows: a capability
      rated target has every target outcome Done, and one rated advanced has every
      advanced outcome Done as well. GV-1.6.1.
  (3) A capability an environment cannot host names the scope, the reason, and the SADD
      outcome its rating rests on there instead.
  (4) Every capability below target has exactly one roadmap entry, and every open entry answers
      one. An entry names target outcomes of its capability, an owner that is the SIP
      team of its outcomes, and a target at the end of the SIP phase that finishes them.
      Ranks run from 1 without a break, and an entry ranks after any entry whose outcomes
      its own depend on in the SIP. An unfunded entry names a risk register entry.
      GV-1.6.2.
  (5) An entry whose outcomes are all Done on the board is recorded as closed, and the
      tracking names the committee it reports to and the annual reassessment. GV-1.6.3.
  (6) Section 6's tables are what this file writes, and the SIP's GV-1.6 record carries
      every roadmap entry.

A date still reading DATE-PENDING counts as the demo clock until the coordinator records it.
Run from the repository root:
    python tools/governance/check_zero_trust.py [zero-trust.yaml]
    python tools/governance/check_zero_trust.py --write
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md')
START, END = '<!-- zero-trust:start -->', '<!-- zero-trust:end -->'
PILLARS = ['User', 'Device', 'Application and Workload', 'Data', 'Network and Environment', 'Automation and Orchestration', 'Visibility and Analytics']
PROTECT_OPERATE = ('ID', 'DI', 'NE', 'AP', 'AI', 'DA', 'DE', 'RS', 'RC')
RATINGS = ('advanced', 'target', 'partial', 'not met')
DONE = ('Done', 'Closed')


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def load_sources():
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    return dict(
        outcomes={o['id']: o for o in deps['outcomes']},
        phases={int(k): v for k, v in deps['phases'].items()},
        board=json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status'],
        risks={r['id'] for r in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8'))['risks']},
        sip=open(os.path.join(ROOT, 'docs', '04-sip', '11-governance.md'), encoding='utf-8').read(),
        charter=open(CHARTER, encoding='utf-8', newline='').read(),
        clock=datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))


def capabilities(z):
    return {c['id']: dict(c, pillar=p['name']) for p in z.get('pillars') or [] for c in p.get('capabilities') or []}


def check(z, src):
    errors, clock, board, outs = [], src['clock'], src['board'], src['outcomes']
    caps = capabilities(z)
    # (1) Pillars and capabilities.
    if [p.get('name') for p in z.get('pillars') or []] != PILLARS:
        errors.append('(1) the seven pillars of the reference architecture must each be listed, in order')
    for p in z.get('pillars') or []:
        for c in p.get('capabilities') or []:
            if not str(c.get('id', '')).startswith(f"{p.get('id')}.") or not c.get('target'):
                errors.append(f"(1) capability {c.get('id')} is not numbered under pillar {p.get('id')}, or names no target outcome")
            for o in (c.get('target') or []) + (c.get('advanced') or []):
                if o not in outs or o.split('-')[0] not in PROTECT_OPERATE:
                    errors.append(f"(1) capability {c.get('id')} rests on {o}, which is not a Protect or Operate outcome in the SADD")
    # (2) The assessment.
    a = z.get('assessment') or {}
    clock_phase = max(k for k, v in src['phases'].items() if v['start'] <= clock.isoformat())
    if not a.get('by') or not a.get('date') or a.get('phase', 99) > clock_phase or a.get('cadence') != 'Periodic (Annual)' \
            or not 0 <= (clock - day(a['date'], clock)).days <= 365:
        errors.append('(2) the assessment names no assessor, or was not run within the last year in a phase the clock has reached')
    ratings = a.get('ratings') or {}
    for cid, c in caps.items():
        r = ratings.get(cid)
        if r not in RATINGS:
            errors.append(f'(2) capability {cid} has no rating')
            continue
        short_t = [o for o in c['target'] if board.get(o) not in DONE]
        short_a = [o for o in c.get('advanced') or [] if board.get(o) not in DONE]
        if r in ('target', 'advanced') and short_t:
            errors.append(f'(2) capability {cid} is rated {r}, but {short_t} are not Done on the board')
        if r == 'advanced' and (short_a or not c.get('advanced')):
            errors.append(f"(2) capability {cid} is rated advanced, but its advanced outcomes {short_a or 'are none'} are not Done")
    for cid in ratings:
        if cid not in caps:
            errors.append(f'(2) rating for {cid}, which is not a capability')
    # (3) What an environment cannot host.
    for n in z.get('not_hostable') or []:
        if n.get('capability') not in caps or n.get('scope') not in (z.get('scope') or []) or not n.get('why') or n.get('instead') not in outs:
            errors.append(f"(3) the capability {n.get('capability')} that {n.get('scope')} cannot host needs a known scope, a reason, and the outcome it rests on instead")
    # (4) The roadmap.
    rm = z.get('roadmap') or []
    below = {cid for cid, r in ratings.items() if r in ('partial', 'not met')}
    answered = [e.get('capability') for e in rm]
    for cid in sorted(below):
        if answered.count(cid) != 1:
            errors.append(f'(4) capability {cid} is below target and has {answered.count(cid)} roadmap entries, not one')
    by_outcome = {}
    for e in rm:
        eid, c = e.get('id'), caps.get(e.get('capability'))
        if e.get('capability') not in below and not e.get('closed'):
            errors.append(f"(4) {eid} answers {e.get('capability')}, which is not rated below target")
        if not c or not e.get('outcomes') or not set(e['outcomes']) <= set(c['target']):
            errors.append(f'(4) {eid} must name target outcomes of its capability')
            continue
        teams = {outs[o]['team'].split(',')[0] for o in e['outcomes']}
        if str(e.get('owner', '')).split(',')[0] not in teams:
            errors.append(f"(4) {eid} is owned by {e.get('owner')}, not the SIP team of its outcomes")
        end = datetime.date.fromisoformat(src['phases'][max(outs[o]['last'] for o in e['outcomes'])]['end'])
        if day(e.get('target'), clock) != end:
            errors.append(f'(4) {eid} targets {e.get("target")}, but the SIP finishes its outcomes on {end}')
        if not e.get('funded') and e.get('risk') not in src['risks']:
            errors.append(f'(4) {eid} is unfunded and names no risk register entry')
        for o in e['outcomes']:
            by_outcome.setdefault(o, []).append(e)
    if sorted(e.get('rank', 0) for e in rm) != list(range(1, len(rm) + 1)):
        errors.append('(4) roadmap ranks must run from 1 without a break')
    # A closed entry met its dependencies when it closed, so only open entries are ordered.
    for e in [x for x in rm if not x.get('closed')]:
        for o in e.get('outcomes') or []:
            for dep in outs.get(o, {}).get('deps') or []:
                for other in by_outcome.get(dep, []):
                    if other is not e and not other.get('closed') and other.get('rank', 0) > e.get('rank', 0):
                        errors.append(f"(4) {e['id']} ranks before {other['id']}, though {o} depends on {dep} in the SIP")
    # (5) Tracking.
    for e in rm:
        if e.get('outcomes') and all(board.get(o) in DONE for o in e['outcomes']) and not e.get('closed'):
            errors.append(f"(5) {e['id']}'s outcomes are all Done on the board, so record its closure and re-rate {e.get('capability')}")
    t = z.get('tracking') or {}
    if not t.get('report_to') or t.get('report_cadence') != 'quarterly' or t.get('reassess_cadence') != 'Periodic (Annual)':
        errors.append('(5) the tracking names no committee, or does not report quarterly and reassess each year')
    # (6) The SIP record.
    rec = src['sip'].split('### GV-1.6', 1)[-1].split('\n### ', 1)[0]
    for e in rm:
        if f"| {e.get('id')} |" not in rec:
            errors.append(f"(6) the SIP's GV-1.6 record does not carry {e.get('id')}; run python tools/sip/build.py")
    return errors


def render(z, src):
    caps = capabilities(z)
    ratings = z['assessment']['ratings']
    a = z['assessment']
    lines = [START, f"The assessment of {a['date']} rated {len(caps)} capabilities across the seven pillars. "
             f"{sum(r in ('target', 'advanced') for r in ratings.values())} are at target level or beyond, and "
             f"{sum(r in ('partial', 'not met') for r in ratings.values())} are below it.", '',
             '| Pillar | Capabilities | Advanced | Target | Partial | Not met |', '|---|---|---|---|---|---|']
    for p in z['pillars']:
        rs = [ratings[c['id']] for c in p['capabilities']]
        lines.append(f"| {p['name']} | {len(rs)} | " + ' | '.join(str(rs.count(k)) for k in RATINGS) + ' |')
    lines += ['', '| Rank | Entry | Capability | Rated | Outcomes to finish | Owner | Target |', '|---|---|---|---|---|---|---|']
    for e in sorted(z['roadmap'], key=lambda e: e['rank']):
        c = caps[e['capability']]
        lines.append(f"| {e['rank']} | {e['id']} | {c['id']} {c['name']} | {ratings[c['id']].capitalize()} | {', '.join(e['outcomes'])} | {e['owner']} | {e['target']} |")
    lines.append(END)
    return '\n'.join(lines)


def sip_rows(z):
    """The roadmap rows build.py writes into the SIP's GV-1.6 record."""
    caps = capabilities(z)
    rows = ['', '**Zero Trust Roadmap:** ranked for closure, from [the zero trust register]'
            '(https://github.com/jessestarkey/Kestrel/blob/main/tools/governance/zero-trust.yaml). Each entry is the story of the outcomes it names.', '',
            '| Rank | Entry | Capability | Outcomes | Owner | Target |', '|---|---|---|---|---|---|']
    for e in sorted(z['roadmap'], key=lambda e: e['rank']):
        rows.append(f"| {e['rank']} | {e['id']} | {e['capability']} {caps[e['capability']]['name']} | {', '.join(e['outcomes'])} | {e['owner']} | {e['target']} |")
    return rows


if __name__ == '__main__':
    argv = sys.argv[1:]
    path = next((a for a in argv if a.endswith('.yaml')), os.path.join(HERE, 'zero-trust.yaml'))
    z = yaml.safe_load(open(path, encoding='utf-8'))
    src = load_sources()
    errors = check(z, src)
    block = render(z, src)
    crlf = '\r\n' in src['charter']
    text = src['charter'].replace('\r\n', '\n')
    if START not in text or END not in text:
        errors.append("(6) Section 6 of the Governance Program Charter has no zero trust markers")
    elif '--write' in argv:
        new = text.split(START, 1)[0] + block + text.split(END, 1)[1]
        open(CHARTER, 'w', encoding='utf-8', newline='').write(new.replace('\n', '\r\n') if crlf else new)
    elif START + text.split(START, 1)[1].split(END, 1)[0] + END != block:
        errors.append('(6) Section 6 is out of date; run python tools/governance/check_zero_trust.py --write')
    if errors:
        sys.exit('Zero trust assessment check failed:\n  ' + '\n  '.join(errors))
    r = z['assessment']['ratings']
    print(f"Zero trust assessment: {len(r)} capabilities rated, {sum(v in ('target', 'advanced') for v in r.values())} at target or beyond, "
          f"{len(z['roadmap'])} roadmap entries ranked and owned")
