"""Check the program's intake of the SCA's deliveries for the ATO decision. RK-1.6.2,
RK-1.6.3, RK-1.7.2, and RK-1.7.3, under Section 2 of the Authorization to Operate page.

Each delivery is filed unchanged in the evidence folder of the activity that receives
it, and deliveries.yaml records its receipt, its digest, its distribution, and the
program's response wherever it misreads the repository. The program never edits a
delivery. It answers in a response record of its own.

The rules --check holds:
  (1) Each delivery's files exist and still have the digest recorded at intake, so no
      delivery has changed since it was filed.
  (2) The register's delivery date is the one the delivery states. It was received on
      that date and recorded on or after it, on or before the clock. A draft review was
      returned after the draft arrived and before the delivery, and a distribution is
      dated between receipt and the clock. Each names a record that exists.
  (3) Every repository path a delivery cites exists, or a response names it.
  (4) Each response names what it answers, the record that shows the program's position,
      and a date between receipt and the clock, and the response record exists and
      carries the response's ID.
  (5) Every recipient a delivery names is on the distribution list the program settled
      in advance, where a risk owner counts through the list's risk owners entry.
  (6) A SAR has one determination for each control the assessment plan's scope recorded,
      each control is in the SCTM, and each determination other than satisfied names a
      finding of the same report or an item on the POA&M.
  (7) A RAR traces both ways: every stated risk comes from a SAR finding, a register
      entry, or a SAR observation, and every SAR finding is in a stated risk. Each stated
      risk is entered in the risk register as the register maps it, with the RAR's score,
      and every register entry the RAR reads exists with the score the RAR gives it. A
      stated risk whose score differs is one the owner re-scored after the RAR arrived,
      in an update that states the new score.
  (8) A RAR names the events on which the SCA reissues it.

Run from the repository root:
    python tools/authorization/intake.py --check [deliveries.yaml]
"""
import datetime as dt, glob, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REGISTER = os.path.join(HERE, 'deliveries.yaml')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import paths as EP  # noqa: E402
PATH = re.compile(r'\b((?:evidence|tools|infra|docs|threat-models)/[\w./*-]*[\w*])')


def day(v):
    return None if v in (None, '', 'DATE-PENDING') else v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def digest(path, root=ROOT):
    return hashlib.sha256(open(os.path.join(root, path), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()


def y(path, root=ROOT):
    return yaml.safe_load(open(os.path.join(root, path), encoding='utf-8'))


def sources(root=ROOT):
    clock = day(json.load(open(os.path.join(root, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    sctm = set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(root, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M))
    return dict(clock=clock, sctm=sctm, root=root, repo=root,
                poam={i['id'] for i in y('tools/poam/poam.yaml', root).get('items') or []},
                risks={r['id']: r for r in y('tools/risk/register.yaml', root).get('risks') or []},
                scope=y('tools/compliance/sap-scope.yaml', root))


def check(reg, s):
    errors, root = [], s['root']
    dist = reg.get('distribution') or []
    owners = {r['owner'] for r in s['risks'].values()}
    data = {}
    for d in reg.get('deliveries') or []:
        did = d.get('id', '?')
        # (1)
        files = d.get('files') or {}
        for f, want in files.items():
            if not os.path.exists(os.path.join(root, f)):
                errors.append(f'(1) {did}: {f} is missing')
            elif digest(f, root) != want:
                errors.append(f'(1) {did}: {f} has changed since intake, and a delivery is never edited')
        yml = next((f for f in files if f.endswith('.yaml')), None)
        body = y(yml, root) if yml and os.path.exists(os.path.join(root, yml)) else {}
        data[did] = (d, body)
        # (2)
        if day(body.get('delivered')) != day(d.get('delivered')):
            errors.append(f"(2) {did}: the register says delivered {d.get('delivered')}, the delivery {body.get('delivered')}")
        rec, got = day(d.get('recorded')), day(d.get('received'))
        if got != day(d.get('delivered')) or not rec or rec < got or rec > s['clock']:
            errors.append(f'(2) {did}: received on its delivery date and recorded after it, on or before the clock')
        dr, ds = d.get('draft_review'), d.get('distributed')
        if dr and not (day(dr.get('received')) <= day(dr.get('returned')) <= got and os.path.exists(os.path.join(root, dr.get('record', '')))):
            errors.append(f'(2) {did}: the draft review is returned before the delivery, with its record')
        if ds and not (got <= day(ds.get('date')) <= s['clock'] and os.path.exists(os.path.join(root, ds.get('record', '')))):
            errors.append(f'(2) {did}: the distribution is dated between receipt and the clock, with its record')
        # (3) and (4)
        responses = d.get('responses') or []
        named = {p for r in responses for p in (r.get('paths') or [])}
        for f in files:
            if not os.path.exists(os.path.join(root, f)):
                continue
            for p in sorted(set(PATH.findall(open(os.path.join(root, f), encoding='utf-8').read()))):
                p = p.rstrip('.')
                repo, now = s.get('repo', root), EP.current(p.rstrip('.'))
                found = glob.glob(os.path.join(repo, now)) if '*' in now else os.path.exists(os.path.join(repo, now))
                if not found and p not in named and now not in named:
                    errors.append(f'(3) {did}: cites {p}, which does not exist, with no response naming it')
        record = d.get('response_record')
        text = open(os.path.join(root, record), encoding='utf-8').read() if record and os.path.exists(os.path.join(root, record)) else None
        if responses and text is None:
            errors.append(f'(4) {did}: its responses need a response record that exists')
        for r in responses:
            if not r.get('id') or not r.get('answers') or not r.get('shown_by') or not day(r.get('sent')):
                errors.append(f"(4) {did}: response {r.get('id')} names what it answers, the record that shows it, and when it was sent")
            elif not (got <= day(r['sent']) <= s['clock']):
                errors.append(f"(4) {did}: response {r['id']} is dated outside receipt and the clock")
            elif text is not None and r['id'] not in text:
                errors.append(f"(4) {did}: response {r['id']} is not in {record}")
            for p in r.get('shown_by') or []:
                if not os.path.exists(os.path.join(root, p)):
                    errors.append(f"(4) {did}: response {r.get('id')} rests on {p}, which does not exist")
        # (5)
        for who in body.get('delivered_to') or []:
            name = who.split(',')[0].strip()
            if who not in dist and not (name in owners and 'The risk owners in tools/risk/register.yaml' in dist):
                errors.append(f'(5) {did}: went to {who}, who is not on the distribution list')
    # (6)
    sar = next((b for d, b in data.values() if d.get('kind') == 'sar'), None)
    if sar:
        det = sar.get('determinations') or []
        controls = [x['control'] for x in det]
        want = set(s['scope'].get('implemented') or []) | set(s['scope'].get('inherited') or [])
        if len(set(controls)) != len(controls):
            errors.append('(6) the SAR has more than one determination for a control')
        for c in sorted(want - set(controls)):
            errors.append(f'(6) the plan scoped {c}, and the SAR has no determination for it')
        for c in sorted(set(controls) - want):
            errors.append(f'(6) the SAR determines {c}, which the plan did not scope')
        for c in sorted(set(controls) - s['sctm']):
            errors.append(f'(6) the SAR determines {c}, which is not in the SCTM')
        fids = {f['id'] for f in sar.get('findings') or []}
        for x in det:
            if x.get('determination') != 'satisfied':
                held = [x.get('finding')] if x.get('finding') else [p.strip() for p in str(x.get('existing_poam') or '').split(',') if p.strip()]
                if not held or not all(h in fids or h in s['poam'] for h in held):
                    errors.append(f"(6) {x['control']} is other than satisfied but names no finding of the SAR or POA&M item")
    # (7) and (8)
    for did, (d, rar) in data.items():
        if d.get('kind') != 'rar':
            continue
        if not sar:
            errors.append(f'(7) {did}: a RAR needs the SAR it was written from')
            continue
        fids = {f['id'] for f in sar.get('findings') or []}
        obs = {o['id'] for o in sar.get('observations') or []}
        stated = [(r['id'], r) for r in rar.get('finding_risks') or []] + [(r['id'], r) for r in rar.get('combined_risks') or []]
        within = set()
        for rid, r in stated:
            parts = r.get('from') or [rid]
            within |= set(parts)
            for p in parts:
                if p not in fids and p not in s['risks'] and p not in obs:
                    errors.append(f'(7) {did}: {rid} rests on {p}, which is no SAR finding, register entry, or SAR observation')
        for f in sorted(fids - within):
            errors.append(f'(7) {did}: SAR finding {f} is in no stated risk')
        mapping = d.get('entered') or {}

        def rescored(e):
            score = f"{e['likelihood']} x {e['impact']}"
            return any(day(u.get('date')) and day(d.get('received')) and day(u['date']) > day(d['received'])
                       and 'Re-scored' in str(u.get('note')) and score in str(u.get('note')) for u in e.get('updates') or [])

        for rid, r in stated:
            e = s['risks'].get(mapping.get(rid))
            if not e:
                errors.append(f'(7) {did}: {rid} is not entered in the risk register')
            elif (e['likelihood'], e['impact']) != (r['likelihood'], r['impact']) and not rescored(e):
                errors.append(f"(7) {did}: {rid} is entered as {e['id']} at {e['likelihood']} x {e['impact']}, not the RAR's {r['likelihood']} x {r['impact']}")
        for r in rar.get('register_entries') or []:
            e = s['risks'].get(r['id'])
            if not e or (e['likelihood'], e['impact']) != (r['likelihood'], r['impact']):
                errors.append(f"(7) {did}: reads {r['id']} at {r['likelihood']} x {r['impact']}, which the register does not hold")
        if not rar.get('reissue_on'):
            errors.append(f'(8) {did}: names no event on which it is reissued')
    return errors


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    reg = yaml.safe_load(open(args[0] if args else REGISTER, encoding='utf-8'))
    if '--check' not in sys.argv:
        sys.exit(__doc__)
    errs = check(reg, sources())
    if errs:
        sys.exit('Assessment delivery intake check failed:\n  ' + '\n  '.join(errs))
    ds = reg['deliveries']
    print(f"Assessment deliveries: {len(ds)} filed unchanged, every cited path present or answered, "
          f"{sum(len(d.get('responses') or []) for d in ds)} responses on record, and the RAR traced both ways and entered")
