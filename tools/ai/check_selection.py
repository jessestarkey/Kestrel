"""Check the model selection records, and write their wiki page. AI-1.3.1 to AI-1.3.3.

The rules, from the AI-1.3 design and AISP Section 2:
  (1) The criteria are word for word the bulleted selection criteria in AISP Section 2,
      which includes the evidence the producer will provide. AI-1.3.1.
  (2) Every model in the use case inventory is covered by exactly one record.
  (3) Every candidate answers each criterion, and states whether it is eligible. An
      ineligible candidate gives the reason it was not shortlisted. Each record weighs
      at least one alternative to the one it selects.
  (4) Every eligible candidate has a risk assessment of its supply chain exposure, its
      license terms, and what its producer attests to about its corpus, with the rest
      recorded as accepted. AI-1.3.2.
  (5) The selected candidate is eligible and is an approved catalog entry that every
      model the record covers relies on. A foundation model comes from the provider's
      catalog inside the IL5 authorization. AI-1.3.2.
  (6) Every record names its residual risks with an owner, and a board selection
      decision that approved it at its version, with quorum and on or before the demo
      clock. AI-1.3.3.
  (7) AISP Section 2 links the records page, and the committed page is what this file
      writes.

Run from the repository root:
    python tools/ai/check_selection.py [selections.yaml]
    python tools/ai/check_selection.py --write     # rewrite the wiki page
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
PAGE = os.path.join(WIKI, 'AI-Model-Selection-Records.md')
B = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/ai'


def load(name):
    return yaml.safe_load(open(os.path.join(HERE, name), encoding='utf-8'))


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def render(sel, catalog):
    names = {e['id']: e['name'] for e in catalog['entries']}
    lines = ['> **Notional system.** KESTREL is fictional. This page stands in for the model selection records in KESTREL\'s '
             'self-hosted Confluence. Its assessments and decisions are invented. License and availability facts come from each '
             "publisher's documentation.", '', '# KESTREL AI Model Selection Records', '',
             'Each record shows how KESTREL chose a model. It lists every candidate considered, its answer to each selection criterion, '
             'the risks assessed for each shortlisted one, the residual risks accepted, and the board decision that approved the choice.', '',
             '**NIST Control Mapping:** RA-3(1) (partial), SA-4 (partial), SR-5(2) (partial), and SR-6 (partial), held through AI-1.3.', '',
             '*Traces to AI-1.3.1, AI-1.3.2, and AI-1.3.3.*', '',
             f'**How it is kept.** The page is generated from [`selections.yaml`]({B}/selections.yaml). A [check]({B}/check_selection.py) '
             'in the Validate infrastructure workflow confirms that every candidate answers the criteria in '
             '[AISP Section 2](AI-ML-Security-Plan#2-model-selection-component-vetting-and-third-party-api-governance), and that every '
             'shortlisted one has a risk assessment. It also confirms each selection is a catalog entry the board approved.', '', '---']
    for r in sel['records']:
        lines += ['', f"## {r['model'].replace('-', ' ').capitalize()} model, version {r['version']}", '',
                  f"**Covers:** {', '.join(r['covers'])}. **Selected:** {names.get(r['selected'], r['selected'])}. **Approved:** {r['decision']}.", '',
                  '| Criterion | ' + ' | '.join(c['name'] for c in r['candidates']) + ' |', '|---|' + '---|' * len(r['candidates'])]
        for k in sel['criteria']:
            lines.append(f'| {k} | ' + ' | '.join(c['answers'].get(k, '') for c in r['candidates']) + ' |')
        lines.append('| Shortlisted | ' + ' | '.join('Yes' if c['eligible'] else f"No. {c.get('reason', '')}" for c in r['candidates']) + ' |')
        lines += ['', '**Risk assessment.**', '']
        for c in r['candidates']:
            if c['eligible']:
                rk = c['risk']
                lines.append(f"- **{c['name']}.** Supply chain: {rk['supply_chain']} License: {rk['license']} "
                             f"Corpus attested: {rk['corpus']['attested']} Accepted: {rk['corpus']['accepted']}")
        lines += ['', '**Residual risks accepted.**', '']
        lines += [f"- {x['risk']}. Owner: {x['owner']}." for x in r['residual_risks']]
    return '\n'.join(lines).rstrip('\n') + '\n'


def check(sel, uses, catalog, board, aisp, clock):
    errors = []
    # (1) Criteria.
    s2 = aisp.split('\n## 2. ', 1)[-1].split('\n## 3. ', 1)[0]
    listed = re.findall(r'^- \*\*([^*]+?)\.\*\* ', s2.split('**Selection criteria.**', 1)[-1].split('\n\n', 2)[1] if '**Selection criteria.**' in s2 else '', re.M)
    if listed != sel.get('criteria'):
        errors.append(f"(1) the criteria {sel.get('criteria')} differ from AISP Section 2's {listed}")
    if 'Evidence' not in (sel.get('criteria') or []):
        errors.append('(1) the criteria must include the evidence the producer will provide')
    # (2) Coverage.
    covered = {}
    for r in sel['records']:
        for m in r.get('covers') or []:
            covered.setdefault(m, []).append(r['model'])
    for m in sorted(uses['models']):
        if len(covered.get(m, [])) != 1:
            errors.append(f'(2) model {m} is covered by {len(covered.get(m, []))} selection records, not one')
    entries = {e['id']: e for e in catalog['entries']}
    decisions = {d['id']: d for d in board.get('selection_decisions') or []}
    groups = [g for g in board.get('quorum') or [] if g != ['sponsor']]
    for r in sel['records']:
        where = f"{r['model']}@{r.get('version')}"
        cands = {c['id']: c for c in r.get('candidates') or []}
        # (3) Candidates.
        if len(cands) < 2:
            errors.append(f'(3) {where}: names no alternative to the one it selects')
        for c in cands.values():
            for k in sel['criteria']:
                if len(str((c.get('answers') or {}).get(k, '')).strip()) < 5:
                    errors.append(f"(3) {where}: {c['id']} does not answer {k}")
            if not isinstance(c.get('eligible'), bool):
                errors.append(f"(3) {where}: {c['id']} does not say whether it is eligible")
            elif not c['eligible'] and not c.get('reason'):
                errors.append(f"(3) {where}: {c['id']} was not shortlisted, with no reason")
            # (4) Risk assessment.
            if c.get('eligible'):
                rk = c.get('risk') or {}
                if not rk.get('supply_chain') or not rk.get('license') or not (rk.get('corpus') or {}).get('attested') \
                        or not (rk.get('corpus') or {}).get('accepted'):
                    errors.append(f"(4) {where}: {c['id']} is shortlisted without its supply chain, license, and corpus assessment")
        # (5) The selection.
        chosen = cands.get(r.get('selected'))
        entry = entries.get(r.get('selected'))
        if not chosen or not chosen.get('eligible'):
            errors.append(f'(5) {where}: selects {r.get("selected")}, which is not a shortlisted candidate')
        if not entry or entry.get('status') != 'approved':
            errors.append(f'(5) {where}: selects {r.get("selected")}, which is not an approved catalog entry')
        else:
            for m in r.get('covers') or []:
                if m not in (entry.get('used_by') or []):
                    errors.append(f"(5) {where}: model {m} does not rely on its selection {entry['id']} in the catalog")
            if 'foundation' in (r.get('covers') or []) and 'Azure OpenAI catalog' not in entry.get('publisher', ''):
                errors.append(f'(5) {where}: a foundation model must come from the provider\'s catalog inside the IL5 authorization')
        # (6) Residual risks and approval.
        if not r.get('residual_risks') or any(not x.get('risk') or not x.get('owner') for x in r['residual_risks']):
            errors.append(f'(6) {where}: names no residual risk, or one without an owner')
        d = decisions.get(r.get('decision'))
        if not d or where not in (d.get('records') or []) or d.get('outcome') != 'approved':
            errors.append(f"(6) {where}: cites {r.get('decision')}, which is not a board selection decision approving it")
        else:
            present = set(d.get('present') or [])
            for g in groups:
                if not present & set(g):
                    errors.append(f"(6) {d['id']} lacked quorum: none of {', '.join(g)} was present")
            if day(d['date'], clock) > clock or day(d['received'], clock) > day(d['date'], clock):
                errors.append(f"(6) {d['id']} is dated after the demo clock or before its request")
    # (7) The page.
    if '(AI-Model-Selection-Records)' not in s2:
        errors.append('(7) AISP Section 2 does not link the selection records page')
    return errors


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--write']
    sel = yaml.safe_load(open(args[0], encoding='utf-8')) if args else load('selections.yaml')
    uses, catalog, board = load('use-cases.yaml'), load('catalog.yaml'), load('board.yaml')
    aisp = open(os.path.join(WIKI, 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = check(sel, uses, catalog, board, aisp, clock)
    page = render(sel, catalog)
    if '--write' in sys.argv:
        open(PAGE, 'w', encoding='utf-8', newline='\n').write(page)
    elif not os.path.exists(PAGE) or open(PAGE, encoding='utf-8').read() != page:
        errors.append('(7) the selection records page is out of date; run python tools/ai/check_selection.py --write')
    if errors:
        sys.exit('Model selection check failed:\n  ' + '\n  '.join(errors))
    print(f"Model selection: {len(sel['records'])} records covering all {len(uses['models'])} models, "
          f"{sum(len(r['candidates']) for r in sel['records'])} candidates weighed against {len(sel['criteria'])} criteria, each approved by the board")
