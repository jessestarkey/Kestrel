"""Check KESTREL's policy as code against the documents it enforces. GV-2.1.5, under Governance
Program Charter Section 1.

as-code.yaml lists each machine-enforceable statement once: the approved document and
section it comes from, the phrase there that states it, the values a machine checks, and
the enforcement points that consume it. The rules:
  (1) Scope. Every policy file an enforcement point reads, namely each Azure Policy
      definition and initiative, each OPA policy, and each Gatekeeper template and
      constraint, is claimed by a statement or excluded with its reason, and every
      statement's paths match files in that scope. Code with no approved statement behind
      it, or a statement with no code, fails.
  (2) Trace. Each statement names a document in the policy framework, a numbered
      section that exists on its page, and a phrase that appears in that section, so an
      engineer encodes what the approved text says rather than transcribing it.
  (3) Values. Each value the statement names appears in at least one of its files, so a
      changed value in the document without the code, or the reverse, shows.
  (4) Citation. Each file cites the activity it implements, in an Azure definition's
      metadata or a policy file's leading comment, and that activity is in the SIP. An
      initiative cites through the definitions it groups, each of which is claimed.
  (5) The charter's Section 1 names this index, and the exclusion of fielded controllers.

Run from the repository root: python tools/policy/check_as_code.py [as-code.yaml]
"""
import fnmatch, glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
ACT = re.compile(r'\b([A-Z]{2}-\d+\.\d+\.\d+)\b')


def sources(path=None):
    idx = yaml.safe_load(open(path or os.path.join(HERE, 'as-code.yaml'), encoding='utf-8'))
    fw = yaml.safe_load(open(os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))
    files = {}
    for pat in idx['scope']:
        for f in glob.glob(os.path.join(ROOT, pat), recursive=True):
            rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
            files[rel] = open(f, encoding='utf-8').read()
    pages = {}
    for d in fw['documents'].values():
        p = os.path.join(WIKI, f"{d.get('page')}.md")
        if d.get('page') and os.path.exists(p):
            pages[d['page']] = open(p, encoding='utf-8').read()
    acts = set(json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['activities'])
    return dict(index=idx, documents=fw['documents'], files=files, pages=pages, activities=acts)


def section(page, number):
    """A numbered section's text, or the appendix's when number is Appendix."""
    head = r'Appendix\b' if str(number) == 'Appendix' else rf'{re.escape(str(number))}\. '
    m = re.search(rf'^## {head}.*?(?=^## |\Z)', page, re.M | re.S)
    return ' '.join(m.group(0).split()) if m else None


def cites(path, text):
    """The activity IDs a policy file cites."""
    if path.endswith('.json'):
        meta = (json.loads(text).get('properties') or {}).get('metadata') or {}
        return {meta['saberActivity']} if meta.get('saberActivity') else set()
    head = []
    for line in text.splitlines():
        if not line.startswith('#'):
            break
        head.append(line)
    return set(ACT.findall('\n'.join(head)))


def check(s):
    errors = []
    idx, files = s['index'], s['files']
    excluded = {x['path']: x for x in idx.get('excluded') or []}
    claimed = set()
    for st in idx['statements']:
        sid = st.get('id', '?')
        mine = sorted(f for f in files if any(fnmatch.fnmatch(f, p) for p in st.get('paths') or []))
        for p in st.get('paths') or []:
            if not any(fnmatch.fnmatch(f, p) for f in files):
                errors.append(f'(1) {sid}: {p} matches no policy file in scope')
        claimed |= set(mine)
        # (2)
        doc = s['documents'].get(st.get('document'))
        if not doc or not doc.get('page'):
            errors.append(f"(2) {sid}: {st.get('document')} is not a document with a page in the policy framework")
        else:
            body = section(s['pages'].get(doc['page'], ''), st.get('section'))
            if body is None:
                errors.append(f"(2) {sid}: {doc['page']} has no Section {st.get('section')}")
            elif ' '.join(str(st.get('text', '')).split()) not in body or not st.get('text'):
                errors.append(f"(2) {sid}: Section {st.get('section')} of {doc['page']} does not say \"{st.get('text')}\"")
        # (3)
        for v in st.get('values') or []:
            if not any(str(v) in files[f] for f in mine):
                errors.append(f'(3) {sid}: no enforcement file carries the value {v!r}')
        if not st.get('values'):
            errors.append(f'(3) {sid}: names no value a machine checks')
    for f in sorted(files):
        if f in excluded:
            if f in claimed:
                errors.append(f'(1) {f} is both claimed and excluded')
            continue
        if f not in claimed:
            errors.append(f'(1) {f} enforces no statement in the index, so it has no approved policy behind it')
            continue
        # (4)
        if '/initiatives/' in f:
            members = [d['policyDefinitionName'] for d in json.loads(files[f])['properties']['policyDefinitions']]
            missing = [m for m in members if f'infra/policy/azure/definitions/{m}.json' not in claimed]
            if not members or missing:
                errors.append(f'(4) {f} groups no claimed definition, or groups {missing}')
            continue
        acts = cites(f, files[f])
        if not acts:
            errors.append(f'(4) {f} cites no activity')
        elif acts - s['activities']:
            errors.append(f'(4) {f} cites {sorted(acts - s["activities"])}, which the SIP does not hold')
    for p in excluded:
        if p not in files:
            errors.append(f'(1) the excluded {p} is not a policy file in scope')
    # (5)
    charter = s['pages'].get('Governance-Program-Charter', '')
    if 'as-code.yaml' not in (section(charter, 1) or '') or 'fielded controllers' not in (section(charter, 1) or ''):
        errors.append('(5) the charter\'s Section 1 does not name the policy as code index and the exclusion of fielded controllers')
    return errors


if __name__ == '__main__':
    path = next((a for a in sys.argv[1:] if a.endswith('.yaml')), None)
    s = sources(path)
    errs = check(s)
    if errs:
        sys.exit('Policy as code check failed:\n  ' + '\n  '.join(errs))
    print(f"Policy as code: {len(s['index']['statements'])} machine-enforceable statements, each traced to its approved section, "
          f"cover all {len(s['files']) - len(s['index'].get('excluded') or [])} policy files the enforcement points read")
