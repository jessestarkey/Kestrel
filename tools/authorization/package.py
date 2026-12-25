"""Check KESTREL's ATO package plan and adjudication log, and write the Authorization to
Operate page's tables. GV-5.7.1 and GV-5.7.2.

The package rules, for package.yaml:
  (1) Every AO requirement is answered by an artifact, and every artifact answers a
      stated requirement.
  (2) Every source an artifact names exists, and every producing outcome is in the SIP.
      Where the SIP sets that outcome a target date, the artifact is ready on or after it.
  (3) Every artifact is ready before the planned submission, which reaches the AO at least
      lead_days before the decision. The decision date is the one the authorization
      record and the assessment calendar carry, and the SAR is ready when the ATO
      assessment is due.
  (4) Once an artifact is packaged, each of its sources still has the digest recorded at
      packaging, so the package never carries a superseded version. Once the package is
      packaged or submitted, every artifact is packaged.
The adjudication rules, for adjudication.yaml:
  (5) Each decision is not submitted, under review, or determined. One under review has a
      submission date, and one determined also has its determination date, duration,
      terms, inherited acceptances, and residual risk acceptances. No date is after the
      clock.
  (6) Every RFI names who asked, when, and what. An answered RFI names its answer. An RFI
      still open past response_days on the clock fails.
  (7) The interim authorization to test agrees with iatt.yaml. The ATO entry agrees with
      the package plan: it is not submitted while the package is not, and it expects the
      plan's decision date.
  (8) An inherited acceptance names a provider on the assessment calendar's leveraged
      list, and a residual risk acceptance names a granted entry in acceptances.yaml.
  (9) The tables on the Authorization to Operate page are the ones this file writes.
  (10) A planned submission whose date the clock has passed, while the package is still
      planned, carries a slipped record: when it was recorded, the reason, the outcomes
      it waits on, and an extension request that is in the adjudication log.

Run from the repository root:
    python tools/authorization/package.py            # write the page's tables
    python tools/authorization/package.py --check
    python tools/authorization/package.py --package  # print each source's digest, for packaging
"""
import datetime as dt, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Authorization-to-Operate.md')
MARK = {'package': ('<!-- package:start -->', '<!-- package:end -->'),
        'adjudication': ('<!-- adjudication:start -->', '<!-- adjudication:end -->')}
STATES = ('not submitted', 'under review', 'determined')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return None if v in (None, '', 'DATE-PENDING') else v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def digest(path, root=ROOT):
    return hashlib.sha256(open(os.path.join(root, path), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()


def targets():
    """Each outcome's SIP target date, from the selections."""
    out = {}
    for line in open(os.path.join(ROOT, 'tools', 'sip', 'selections.py'), encoding='utf-8'):
        m = re.match(r"^'([A-Z]{2}-\d+\.\d+)': dict\(.*?target='(\d{4}-\d{2}-\d{2})'", line)
        if m:
            out[m.group(1)] = dt.date.fromisoformat(m.group(2))
    return out


def sources():
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    acc = y('tools', 'risk', 'acceptances.yaml')
    return dict(package=y('tools', 'authorization', 'package.yaml'), adjudication=y('tools', 'authorization', 'adjudication.yaml'),
                iatt=y('tools', 'authorization', 'iatt.yaml'), calendar=y('tools', 'compliance', 'assessments.yaml'),
                outcomes={o['id']: o['title'] for o in deps['outcomes']}, targets=targets(),
                granted={a['id'] for a in (acc.get('acceptances') or []) if a.get('status') == 'granted'},
                clock=dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']),
                root=ROOT)


def check(s):
    errors = []
    p, sub = s['package'], s['package']['submission']
    reqs = {r['id'] for r in p['requirements']['items']}
    arts = p['artifacts']
    # (1)
    answered = {r for a in arts for r in a.get('answers') or []}
    for r in sorted(reqs - answered):
        errors.append(f'(1) no artifact answers requirement {r}')
    for a in arts:
        for r in a.get('answers') or []:
            if r not in reqs:
                errors.append(f"(1) {a['id']} answers {r}, which the AO did not state")
        if not a.get('answers'):
            errors.append(f"(1) {a['id']} answers no requirement")
    # (2)
    for a in arts:
        for f in a.get('source') or []:
            if not os.path.exists(os.path.join(s['root'], f)):
                errors.append(f"(2) {a['id']} names {f}, which does not exist")
        o = a.get('produced_by')
        if o not in s['outcomes']:
            errors.append(f"(2) {a['id']} is produced by {o}, which is not an outcome in the SIP")
        elif o in s['targets'] and day(a['ready_by']) < s['targets'][o]:
            errors.append(f"(2) {a['id']} is ready by {a['ready_by']}, before {o}'s SIP target of {s['targets'][o]}")
    # (3)
    planned, decision = day(sub['planned']), day(sub['decision'])
    for a in arts:
        if day(a['ready_by']) >= planned:
            errors.append(f"(3) {a['id']} is ready by {a['ready_by']}, not before the planned submission on {planned}")
    if (decision - planned).days < p['requirements']['lead_days']:
        errors.append(f"(3) the planned submission on {planned} is less than {p['requirements']['lead_days']} days before the decision")
    for name, other in (('the authorization record', s['iatt']['decision']['ato_decision']), ('the assessment calendar', s['calendar']['cycles']['ato_decision'])):
        if day(other) != decision:
            errors.append(f'(3) the decision date {decision} differs from {name}, {other}')
    sar = next((a for a in arts if a['id'] == 'sar'), None)
    if not sar or day(sar['ready_by']) != day(s['calendar']['cycles']['ato_assessment']['due']):
        errors.append('(3) the SAR must be ready when the ATO assessment is due')
    # (4)
    for a in arts:
        pk = a.get('packaged')
        if pk:
            for f in a.get('source') or []:
                rec = (pk.get('digests') or {}).get(f)
                if not rec:
                    errors.append(f"(4) {a['id']} is packaged without a digest for {f}")
                elif os.path.exists(os.path.join(s['root'], f)) and digest(f, s['root']) != rec:
                    errors.append(f"(4) {a['id']} is superseded: {f} changed after it was packaged on {pk.get('date')}")
        elif sub['status'] in ('packaged', 'submitted'):
            errors.append(f"(4) the package is {sub['status']}, but {a['id']} is not packaged")
    # (5) and (6)
    adj = s['adjudication']
    for d in adj['decisions']:
        st = d.get('status')
        if st not in STATES:
            errors.append(f"(5) {d['id']} has status {st}, not one of {', '.join(STATES)}")
            continue
        need = {'not submitted': [], 'under review': ['submitted'],
                'determined': ['submitted', 'determined', 'ends', 'terms', 'inherited_accepted', 'residual_risk']}[st]
        for k in need:
            if d.get(k) is None:
                errors.append(f"(5) {d['id']} is {st} but records no {k}")
        for k in ('submitted', 'determined'):
            if day(d.get(k)) and day(d[k]) > s['clock']:
                errors.append(f"(5) {d['id']} is {k} on {d[k]}, after the clock")
        for r in d.get('rfis') or []:
            for k in ('id', 'from', 'received', 'question'):
                if not r.get(k):
                    errors.append(f"(6) an RFI on {d['id']} records no {k}")
            if r.get('answered') and not r.get('answer'):
                errors.append(f"(6) {r.get('id')} is answered but names no answer")
            if not r.get('answered') and day(r.get('received')) and (s['clock'] - day(r['received'])).days > adj['response_days']:
                errors.append(f"(6) {r.get('id')} has been open more than {adj['response_days']} days")
        # (8)
        leveraged = {x['provider'] for x in s['calendar'].get('leveraged') or []}
        for prov in d.get('inherited_accepted') or []:
            if prov not in leveraged:
                errors.append(f"(8) {d['id']} accepts {prov}, which the assessment calendar does not leverage")
        for acc in d.get('residual_risk') or []:
            if acc not in s['granted']:
                errors.append(f"(8) {d['id']} carries {acc}, which is not a granted acceptance")
    # (7)
    byid = {d['id']: d for d in adj['decisions']}
    # (10)
    slip = sub.get('slipped')
    if sub['status'] == 'planned' and planned < s['clock']:
        if not slip:
            errors.append(f'(10) the planned submission on {planned} has passed without a submission or a slipped record')
        else:
            for k in ('recorded', 'reason', 'waiting_on', 'extension_request'):
                if not slip.get(k):
                    errors.append(f'(10) the slipped record names no {k}')
            if day(slip.get('recorded')) and not planned <= day(slip['recorded']) <= s['clock']:
                errors.append(f"(10) the slip is recorded on {slip['recorded']}, not between the planned date and the clock")
            for o in slip.get('waiting_on') or []:
                if o not in s['outcomes']:
                    errors.append(f'(10) the slip waits on {o}, which is not an outcome in the SIP')
            if slip.get('extension_request') and slip['extension_request'] not in byid:
                errors.append(f"(10) the slip names {slip['extension_request']}, which is not in the adjudication log")
    i, iatt = byid.get('IATT-2028'), s['iatt']['decision']
    if not i:
        errors.append('(7) the interim authorization to test is missing from the log')
    elif (day(i.get('submitted')), day(i.get('determined')), day(i.get('ends')), i.get('type')) != \
            (day(iatt['requested']), day(iatt['granted']), day(iatt['ends']), iatt['type']):
        errors.append('(7) the interim authorization to test differs from iatt.yaml')
    a = byid.get('ATO-2029')
    if not a:
        errors.append('(7) the ATO decision is missing from the log')
    else:
        if sub['status'] != 'submitted' and a.get('status') != 'not submitted':
            errors.append(f"(7) the ATO entry is {a.get('status')}, but the package is {sub['status']}")
        if a.get('status') == 'not submitted' and day(a.get('expected')) != decision:
            errors.append(f"(7) the ATO entry expects {a.get('expected')}, but the package plan serves {decision}")
    return errors


def tables(s):
    p, sub = s['package'], s['package']['submission']
    reqs = {r['id']: r['text'] for r in p['requirements']['items']}
    slip = sub.get('slipped')
    missed = (f" The planned date passed without a submission, recorded on {slip['recorded']}: {slip['reason'][0].lower() + slip['reason'][1:]}. "
              f"The ISSM sets a new date once {' and '.join(slip['waiting_on'])} deliver, and request {slip['extension_request']} asks the "
              'government AO to extend the interim authorization to test meanwhile.') if slip else ''
    L = [f"**Submission:** through {sub['path']} by {sub['by']}, planned for {sub['planned']}, for the decision on {sub['decision']}. Status: {sub['status']}.{missed}", '',
         '| Artifact | Answers | Produced by | Ready by | Packaged |', '|---|---|---|---|---|']
    for a in p['artifacts']:
        pk = a.get('packaged')
        L.append(f"| {a['name']} | {', '.join(a['answers'])} | {a['produced_by']}, {s['outcomes'].get(a['produced_by'], 'unknown')} | {a['ready_by']} | "
                 f"{pk['date'] if pk else 'Not yet'} |")
    L += ['', '| Requirement | What the AO requires |', '|---|---|'] + [f'| {k} | {v} |' for k, v in reqs.items()]
    package = '\n'.join(L)
    A = ['| Decision | Type | Status | Submitted | Determined or expected | Ends | RFIs, open of total |', '|---|---|---|---|---|---|---|']
    for d in s['adjudication']['decisions']:
        rf = d.get('rfis') or []
        A.append(f"| {d['id']} | {d['type']} | {d['status'].capitalize()} | {d.get('submitted') or 'Not yet'} | "
                 f"{d.get('determined') or d.get('expected') or 'Not set'} | {d.get('ends') or 'Set by the decision'} | "
                 f"{sum(not r.get('answered') for r in rf)} of {len(rf)} |")
    return {'package': package, 'adjudication': '\n'.join(A)}


def write(text, s):
    nl = '\r\n' if '\r\n' in text else '\n'
    for k, body in tables(s).items():
        a, b = MARK[k]
        text = re.sub(re.escape(a) + r'.*?' + re.escape(b), lambda _: nl.join([a, body.replace('\n', nl), b]), text, flags=re.S)
    return text


if __name__ == '__main__':
    s = sources()
    if '--package' in sys.argv:
        for a in s['package']['artifacts']:
            for f in a.get('source') or []:
                print(f"{a['id']}: {f} {digest(f)}")
        sys.exit(0)
    old = open(PAGE, encoding='utf-8', newline='').read()
    new = write(old, s)
    if '--check' in sys.argv:
        errs = check(s)
        if any(m not in old for pair in MARK.values() for m in pair):
            errs.append('(9) the Authorization to Operate page lacks its table markers')
        elif new != old:
            errs.append('(9) the tables on the Authorization to Operate page are out of date. Run python tools/authorization/package.py')
        if errs:
            sys.exit('ATO package check failed:\n  ' + '\n  '.join(errs))
        n = len(s['package']['artifacts'])
        print(f"ATO package: {n} artifacts answer the AO's {len(s['package']['requirements']['items'])} requirements, "
              f"planned for {s['package']['submission']['planned']}, none superseded, and {len(s['adjudication']['decisions'])} decisions tracked")
    else:
        open(PAGE, 'w', encoding='utf-8', newline='').write(new)
        print('Wrote the package and adjudication tables to the Authorization to Operate page')
