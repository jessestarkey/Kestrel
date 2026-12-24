"""Compare each policy and governing plan with the tailored controls it carries out, with
the compliance review assistant, and flag each control part no statement addresses for the
document's owner. GV-2.1.6, under Governance Program Charter Section 1 and the AI/ML
Governance Charter's Section 7.

At each document's yearly review, its owner runs the policy-gap task of the compliance
review assistant (tools/ai/review_assist.py). The controls a document carries out come
from the policy framework: the System Security Policy carries out the policy half of each
family's first control, and a standard or procedure carries out every SCTM control in the
families whose statements name it. Their statement text comes from NIST's OSCAL catalog,
trimmed to the SCTM's controls in tools/sctm/data/control-statements.json.

A plan is often longer than one request may carry, so the task works section by section.
Each request holds one section of the document and one group of control parts, and the
assistant names each part the section addresses, quoting the statement that does. A part
counts as addressed only when that quote is in the section. Every part no section
addresses becomes a flag, which quotes the control text, so the gap is found by the
script from verified answers rather than asserted by the model.

Each flag waits in gap-analysis.yaml until the document's owner decides it with the ISSM.
An accepted flag names the page changed to address it. A flag set aside, for a part
another document or an inherited provider holds, gives its reason.

Run from the repository root:
  python tools/policy/gap.py --plan OUT.json [--doc KEY]      (the requests, for review or --send)
  python tools/policy/gap.py --send REQUESTS.json             (on the triage host)
  python tools/policy/gap.py --check [gap-analysis.yaml]
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402

TASK = 'policy-gap'
REGISTER = os.path.join(HERE, 'gap-analysis.yaml')
STATEMENTS = os.path.join(ROOT, 'tools', 'sctm', 'data', 'control-statements.json')
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
# The policy half of a family's first control: the policy's content and its consistency
# with law, which is all the System Security Policy itself carries out.
POLICY_PARTS = ('a.1.', 'a.1.(a)', 'a.1.(b)')
PART_CHARS = 12000
SECTION_CHARS = 12000


def framework():
    return yaml.safe_load(open(os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))


def sctm():
    return set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M))


def parts_for(key, fw=None, text=None, controls=None):
    """The control parts a document carries out, as (part key, text) pairs."""
    fw = fw or framework()
    text = text or json.load(open(STATEMENTS, encoding='utf-8'))['controls']
    controls = controls or sctm()
    out = []
    if fw['documents'][key]['tier'] == 'policy':
        for fam in sorted(fw['statements']):
            for p in text.get(f'{fam}-1', []):
                if p['part'] in POLICY_PARTS:
                    out.append((f"{fam}-1 {p['part']}", p['text']))
        return out
    fams = sorted(f for f, s in fw['statements'].items() if key in (s.get('procedures') or []))
    for c in sorted(controls, key=lambda c: (c.split('-')[0], int(re.match(r'[A-Z]{2}-(\d+)', c)[1]), c)):
        if c.split('-')[0] in fams:
            for p in text.get(c, []):
                label = p['part'] if p['part'] != c else ''
                out.append((f'{c} {label}'.strip(), p['text']))
    return out


def sections(page):
    """A wiki page's sections, each cut to fit beside a group of control parts."""
    text = open(os.path.join(WIKI, f'{page}.md'), encoding='utf-8').read()
    out = []
    for i, chunk in enumerate(re.split(r'\n(?=## )', text)):
        title = chunk.splitlines()[0].lstrip('# ').strip() if chunk.strip() else ''
        if title in ('Document Control', 'Approval', 'Periodic Review and Revision') or not chunk.strip():
            continue
        for j in range(0, len(chunk), SECTION_CHARS):
            out.append({'id': f'{page}#{i}.{j // SECTION_CHARS}', 'text': chunk[j:j + SECTION_CHARS]})
    return out


def groups(parts, key):
    out, cur, size = [], [], 0
    for k, t in parts:
        line = f'{k}: {t}'
        if cur and size + len(line) > PART_CHARS:
            out.append(cur)
            cur, size = [], 0
        cur.append(line)
        size += len(line) + 1
    if cur:
        out.append(cur)
    return [{'id': f'controls/{key}/{n}', 'text': 'Control parts\n' + '\n'.join(g)} for n, g in enumerate(out)]


def plan(keys=None):
    fw = framework()
    keys = keys or [k for k, d in fw['documents'].items() if d.get('page') and parts_for(k, fw)]
    out = []
    for key in keys:
        page = fw['documents'][key]['page']
        parts = parts_for(key, fw)
        part_recs, secs = groups(parts, key), sections(page)
        for s in secs:
            for g in part_recs:
                out.append({'doc': key, 'records': [g, s], 'body': RA.request(TASK, [g, s], note=f'The document is {page}. Name each control part this section addresses.')[0]})
    return out


def extra(recs):
    """The task's own test: an addressed proposal names a part in its request, and claims
    only that the part is addressed."""
    keys = {line.split(': ', 1)[0] for r in recs if r['id'].startswith('controls/') for line in r['text'].splitlines()[1:]}

    def test(p):
        if p['subject'] not in keys:
            return f"{p['subject']} is not a control part in the request"
        return None if p['claim'] == 'addressed' else f"the claim {p['claim']!r} is not addressed"
    return test


def gaps(key, verified, fw=None):
    """The flags for every part no verified answer addresses, each quoting the control."""
    addressed = {p['subject'] for p in verified if p['verified']}
    return [{'subject': k, 'claim': 'not addressed', 'cites': [{'record': f'controls/{key}', 'quote': t}], 'verified': True}
            for k, t in parts_for(key, fw) if k not in addressed]


def applied(fw=None):
    pages = {d['page'] for d in (fw or framework())['documents'].values() if d.get('page')}

    def test(flag):
        return None if any(p in flag.get('change', '') for p in pages) else 'names no policy framework page in its change'
    return test


def check(path=REGISTER, **kw):
    errors = RA.check_runs(path, TASK, applied=applied(), **kw)
    # (6) The vendored control text covers every SCTM control, so no part goes unread.
    have = set(json.load(open(STATEMENTS, encoding='utf-8'))['controls'])
    for c in sorted(sctm() - have):
        errors.append(f'(6) {c}: is in the SCTM but has no statement text in control-statements.json')
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('Policy gap analysis check failed:\n  ' + '\n  '.join(errs))
        runs = yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'Policy gap analysis: {len(runs)} assistant runs, every flag decided within its window, every accepted flag naming '
              'the page it changed, and control text for every SCTM control')
    elif '--plan' in argv:
        keys = [argv[argv.index('--doc') + 1]] if '--doc' in argv else None
        reqs = plan(keys)
        json.dump({'task': TASK, 'requests': reqs}, open(argv[-1], 'w', encoding='utf-8'), indent=1)
        print(f"{len({r['doc'] for r in reqs})} documents in {len(reqs)} requests, written to {argv[-1]}")
    elif '--send' in argv:
        plan_ = json.load(open(argv[-1], encoding='utf-8'))
        fw, runs = framework(), []
        for key in sorted({r['doc'] for r in plan_['requests']}):
            found = []
            for r in (x for x in plan_['requests'] if x['doc'] == key):
                text = RA.send(r['body'])
                if text is None:
                    sys.exit(f'the output guard withheld a request for {key}, so its owner reads it by hand this year')
                found += RA.verify(text, r['records'], extra(r['records']))
            runs.append(RA.run_record(TASK, gaps(key, found, fw), f'PGA-{key}', RA.clock().isoformat(), RA.scope()['runs_on']['foundation'], 1))
        print(yaml.safe_dump({'runs': runs}, sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
