"""Compare each SSP capability narrative with the SADD, the Security Implementation Plan,
and the configuration held as code, with the compliance review assistant, and flag each
claim the sources do not support for the narrative's author. GV-5.3.5, under SSP Section
9 and the AI/ML Governance Charter's Section 7.

Before each SSP version goes to the AO, the ISSM runs the ssp-consistency task of the
compliance review assistant (tools/ai/review_assist.py) over every narrative the version
changes. For one capability it reads:
  the narrative, split into numbered sentences
  the SADD design intent of each of its outcomes (tools/sadd/intent/)
  each outcome's selection and tailoring in the Security Implementation Plan
  the configuration the capability's evidence records name as Real artifacts
The sources rarely fit one request, so each request holds the narrative and a share of
the sources. The assistant names each sentence a source supports, and each a source
contradicts, quoting the source. A sentence counts as supported only when the quote is
in the source it cites. Every sentence no source supports becomes a flag, and so does
every verified contradiction, so a flag rests on the sources rather than on the model's
judgment alone.

Each flag waits in consistency.yaml until the narrative's author, the ISSM or an ISSO,
decides it. An accepted flag changes the narrative, so --check confirms the flagged
sentence no longer stands in it. A flag set aside, for a sentence describing a process
no file records, gives its reason.

Run from the repository root:
  python tools/ssp/consistency.py --plan OUT.json CAP [CAP ...]   (the requests, for review or --send)
  python tools/ssp/consistency.py --send REQUESTS.json             (on the triage host)
  python tools/ssp/consistency.py --check [consistency.yaml]
"""
import glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import paths as EP  # noqa: E402

TASK = 'ssp-consistency'
REGISTER = os.path.join(HERE, 'consistency.yaml')
NARRATIVES = os.path.join(HERE, 'narrative')
SOURCE_CHARS = 12000
FILE_CHARS = 6000
LINK = re.compile(r'\]\(https://github\.com/jessestarkey/Kestrel/blob/main/([^)#]+)')


def sentences(cap, root=ROOT):
    """The narrative's sentences, numbered in order."""
    text = open(os.path.join(root, 'tools', 'ssp', 'narrative', f'{cap}.md'), encoding='utf-8').read()
    out = []
    for para in re.split(r'\n\s*\n', text):
        para = ' '.join(para.split())
        out += [s for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])', para) if s]
    return [(f'S{i}', s) for i, s in enumerate(out, 1)]


def tailoring():
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'sip'))
    import selections as S
    out = {}
    for name in ('OUT', 'MANAGE', 'OPERATE'):
        out.update(getattr(S, name, {}))
    return out


def sources(cap, root=ROOT):
    """The records a capability's narrative is read against."""
    deps = json.load(open(os.path.join(root, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    outcomes = sorted(o['id'] for o in deps['outcomes'] if o['cap'] == cap)
    sel, out, files = tailoring(), [], set()
    for o in outcomes:
        p = os.path.join(root, 'tools', 'sadd', 'intent', f'{o}.md')
        if os.path.exists(p):
            out.append({'id': f'intent/{o}', 'text': open(p, encoding='utf-8').read()})
        s = sel.get(o) or {}
        if s:
            out.append({'id': f'sip/{o}', 'text': f"Tools: {', '.join(s.get('tools') or [])}. Team: {s.get('team', 'the capability team')}. "
                                                    f"Tailoring: {s.get('tailoring', '')}"})
        for ev in sorted(glob.glob(EP.outcome_pattern(o, 'README.md', evidence=os.path.join(root, 'evidence')))):
            for line in open(ev, encoding='utf-8'):
                if '| Real' in line:
                    files |= {f for f in LINK.findall(line) if not f.endswith('.md') and os.path.isfile(os.path.join(root, f))}
    for f in sorted(files):
        out.append({'id': f, 'text': open(os.path.join(root, f), encoding='utf-8', errors='replace').read()[:FILE_CHARS]})
    return out


def chunks(items, limit):
    """Group (id, text) items so each group's text stays under limit."""
    out, cur, size = [], [], 0
    for item in items:
        n = len(item[1]) + len(item[0]) + 2
        if cur and size + n > limit:
            out.append(cur)
            cur, size = [], 0
        cur.append(item)
        size += n
    return out + ([cur] if cur else [])


def plan(caps, root=ROOT):
    """One request for each pairing of a share of the narrative with a share of its sources,
    so every sentence meets every source while each request fits the gateway."""
    out = []
    for cap in caps:
        parts = chunks(sentences(cap, root), SOURCE_CHARS)
        groups = chunks([(s['id'], s['text']) for s in sources(cap, root)], SOURCE_CHARS)
        for n, part in enumerate(parts):
            narrative = {'id': f'narrative/{cap}/{n}', 'text': 'Narrative sentences\n' + '\n'.join(f'{k}: {t}' for k, t in part)}
            for g in groups:
                recs = [narrative] + [{'id': i, 'text': t} for i, t in g]
                out.append({'cap': cap, 'records': recs,
                            'body': RA.request(TASK, recs, note='Name each numbered sentence these sources support or contradict.')})
    return out


def extra(recs):
    """The task's own test: the subject is a numbered sentence of the narrative, and the
    claim is supported, or contradicted with what disagrees."""
    keys = {line.split(': ', 1)[0] for r in recs if r['id'].startswith('narrative/') for line in r['text'].splitlines()[1:]}

    def test(p):
        if p['subject'] not in keys:
            return f"{p['subject']} is not a numbered sentence in the request"
        if p['claim'] == 'supported' or p['claim'].startswith('contradicted:'):
            return None
        return f"the claim {p['claim']!r} is neither supported nor contradicted"
    return test


def flags(cap, found, root=ROOT):
    """A flag for each sentence no verified answer supports, and for each verified contradiction."""
    sent = dict(sentences(cap, root))
    ok = {p['subject'] for p in found if p['verified'] and p['claim'] == 'supported'}
    out = [{'subject': f'tools/ssp/narrative/{cap}.md', 'claim': f'{k} is not supported by any source',
            'cites': [{'record': f'tools/ssp/narrative/{cap}.md', 'quote': s}], 'verified': True} for k, s in sent.items() if k not in ok]
    for p in found:
        if p['verified'] and p['claim'].startswith('contradicted:'):
            out.append({'subject': f'tools/ssp/narrative/{cap}.md', 'claim': f"{p['subject']} {p['claim']}",
                        'cites': [{'record': f'tools/ssp/narrative/{cap}.md', 'quote': sent[p['subject']]}] + p['cites'], 'verified': True})
    return out


def applied(root=ROOT):
    """An accepted flag must have changed the narrative: the flagged sentence is gone."""
    def test(flag):
        path = os.path.join(root, flag.get('subject', ''))
        if not flag.get('subject', '').startswith('tools/ssp/narrative/') or not os.path.exists(path):
            return f"names {flag.get('subject')}, which is not an SSP narrative"
        text = ' '.join(open(path, encoding='utf-8').read().split())
        quote = ' '.join(flag['cites'][0]['quote'].split())
        return f"was accepted, but {flag['subject']} still carries the flagged sentence" if quote in text else None
    return test


def check(path=REGISTER, root=ROOT, **kw):
    return RA.check_runs(path, TASK, deciders=RA.holders('ISSM') | RA.holders('ISSO'), applied=applied(root), **kw)


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('SSP narrative consistency check failed:\n  ' + '\n  '.join(errs))
        runs = yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'SSP narrative consistency: {len(runs)} assistant runs, every flag decided by the ISSM or an ISSO within its window, '
              'and every accepted flag gone from its narrative')
    elif '--plan' in argv:
        i = argv.index('--plan')
        out, caps = argv[i + 1], argv[i + 2:] or sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(NARRATIVES, '*.md')))
        reqs = plan(caps)
        json.dump({'task': TASK, 'requests': reqs}, open(out, 'w', encoding='utf-8'), indent=1)
        print(f'{len(caps)} narratives in {len(reqs)} requests, written to {out}')
    elif '--send' in argv:
        plan_ = json.load(open(argv[-1], encoding='utf-8'))
        runs = []
        for cap in sorted({r['cap'] for r in plan_['requests']}):
            found = []
            for r in (x for x in plan_['requests'] if x['cap'] == cap):
                for body in r['body']:
                    text = RA.send(body)
                    if text is None:
                        sys.exit(f'the output guard withheld a request for {cap}, so its author reads it by hand for this version')
                    found += RA.verify(text, r['records'], extra(r['records']))
            runs.append(RA.run_record(TASK, flags(cap, found), f'SSC-{cap}', RA.clock().isoformat(), RA.scope()['runs_on']['foundation'], 1))
        print(yaml.safe_dump({'runs': runs}, sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
