"""AI-assisted detection rule drafting from a threat intelligence report. DE-1.3.8, under
CMP Section 11 and the AI/ML Governance Charter's Section 7.

The task runs on the alert triage service as AIUC-006's rule-drafting task, so it calls the
foundation model through the AI gateway as the alert-triage principal, under the rule
drafting prompt (PRM-008). It never writes a rule. It proposes drafts, and a Security Team
detection engineer accepts or rejects each one in drafts.yaml. An accepted draft enters
infra/splunk/detections/ only through a merge request under the rule pipeline (DE-1.3.6),
which backtests it like any other rule.

A run has four steps:
  (1) records() splits the report into one record per paragraph, and adds a record of the
      indexes and sourcetypes sources.yaml defines and one of the existing rules for the
      techniques the report names, so the assistant drafts only what is new.
  (2) review_assist.request() and send() build and post the requests, as for the
      compliance review tasks.
  (3) verify() holds each draft to the task's tests. It cites a report record and quotes
      it exactly. Its technique is one the cited report text names. Its search reads only
      defined indexes and never writes, deletes, sends, or runs anything. It carries an
      event it must fire on and one it must stay quiet on. Anything else is unverified.
  (4) The drafts enter drafts.yaml as pending. An accepted draft names its merge request
      and the detection it became, and that detection carries drafted_from with the
      draft's ID, so a drafted rule always traces to the analyst who accepted it.

The report's text never enters this repository. A run names the report by its handling ID.

Run from the repository root:
    python infra/detection/drafting.py --plan REPORT.txt REPORT-ID
    python infra/detection/drafting.py --check [drafts.yaml] [detections-dir]
"""
import glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist  # noqa: E402

TASK = 'rule-drafting'
PROMPT = 'PRM-008'
FIELDS = ('RULE', 'BEHAVIOR', 'TECHNIQUE', 'SEVERITY', 'SEARCH', 'FIRES ON', 'QUIET ON')
SEVERITIES = ('critical', 'high', 'medium', 'low', 'informational')
TECH = re.compile(r'\b(T1\d{3}(?:\.\d{3})?|T0\d{3}|AML\.T\d{4}(?:\.\d{3})?)\b')
# Search commands a detection may never run, since a rule only reads and counts.
WRITES = re.compile(r'\|\s*(outputlookup|outputcsv|collect|delete|sendemail|sendalert|script|run|map|tscollect|mcollect|meventcollect)\b', re.I)
DET_DIR = os.path.join(ROOT, 'infra', 'splunk', 'detections')


def indexes():
    return set(yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))['indexes'])


def detections(directory=DET_DIR):
    out = {}
    for p in sorted(glob.glob(os.path.join(directory, '*.yaml'))):
        for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']:
            out[d['name']] = dict(d, file=os.path.basename(p))
    return out


def records(report_text, report_id):
    """The report as one record per paragraph, plus the collected data and existing rules."""
    paras = [p.strip() for p in re.split(r'\n\s*\n', report_text) if p.strip()]
    recs = [{'id': f'{report_id}-p{i}', 'text': p} for i, p in enumerate(paras, 1)]
    src = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'splunk', 'sources.yaml'), encoding='utf-8'))
    recs.append({'id': 'collected-data', 'text': '\n'.join(
        f"index={s['index']} sourcetype={', '.join(s['parser']['sourcetype']) if isinstance(s['parser'].get('sourcetype'), list) else s['parser'].get('sourcetype', s['parser'].get('product', ''))}: {s['what']}"
        for s in src['sources'] if s.get('status') == 'configured')})
    named = set(TECH.findall(report_text))
    corr = yaml.safe_load(open(os.path.join(HERE, 'correlation.yaml'), encoding='utf-8'))['rules'].get('custom') or []
    cov = yaml.safe_load(open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8'))['techniques']
    have = sorted({b for t in named for b in (cov.get(t) or {}).get('by') or []} |
                  {c['rule'] for c in corr if set(c.get('techniques') or []) & named})
    recs.append({'id': 'existing-rules', 'text': 'Rules KESTREL already has for the techniques the report names: ' + ('; '.join(have) or 'none')})
    return recs


def parse(text):
    """Each RULE block in an answer, with its fields and its citations."""
    out = []
    for block in re.findall(r'^RULE:.*?^END RULE', text or '', re.M | re.S):
        f = {}
        for line in block.splitlines():
            m = re.match(r'^(RULE|BEHAVIOR|TECHNIQUE|SEVERITY|SEARCH|FIRES ON|QUIET ON):\s*(.*)$', line.strip())
            if m:
                f[m.group(1)] = m.group(2).strip()
        cites = [{'record': c['id'].strip(), 'quote': c['quote']} for c in review_assist.CITE.finditer(f.get('BEHAVIOR', ''))]
        behavior = review_assist.CITE.sub('', f.get('BEHAVIOR', '')).strip()
        out.append({'subject': f.get('RULE', ''), 'claim': behavior, 'cites': cites, 'fields': f})
    return out


def verify(text, recs, known_indexes=None):
    """Each draft with verified set, and the reasons for any that are not."""
    known_indexes = known_indexes if known_indexes is not None else indexes()
    by_id = {r['id']: r['text'] for r in recs}
    out = []
    for p in parse(text):
        f, reasons = p['fields'], []
        missing = [k for k in FIELDS if not f.get(k)]
        if missing:
            reasons.append('lacks ' + ', '.join(missing))
        report_cites = [c for c in p['cites'] if c['record'] in by_id and c['record'] not in ('collected-data', 'existing-rules')]
        if not report_cites:
            reasons.append('cites no report passage')
        for c in p['cites']:
            if c['record'] not in by_id:
                reasons.append(f"cites {c['record']}, which was not in the request")
            elif review_assist.norm(c['quote']) not in review_assist.norm(by_id[c['record']]):
                reasons.append(f"quotes text {c['record']} does not hold")
        tech = f.get('TECHNIQUE', '')
        if not TECH.fullmatch(tech) or not any(tech in by_id[c['record']] for c in report_cites):
            reasons.append(f'names technique {tech!r}, which the cited report text does not give')
        if f.get('SEVERITY') not in SEVERITIES:
            reasons.append(f"severity {f.get('SEVERITY')!r} is not one routing.yaml knows")
        search = f.get('SEARCH', '')
        used = set(re.findall(r'\bindex\s*=\s*"?([A-Za-z0-9_]+)', search))
        if not used:
            reasons.append('its search names no index')
        if used - known_indexes:
            reasons.append(f'its search reads {sorted(used - known_indexes)}, which sources.yaml does not define')
        if WRITES.search(search):
            reasons.append('its search writes, sends, or runs something')
        for k in ('FIRES ON', 'QUIET ON'):
            try:
                json.loads(f.get(k) or '')
            except ValueError:
                reasons.append(f'its {k.lower()} event is not one line of JSON')
        p['verified'] = not reasons
        if reasons:
            p['unverified_because'] = '; '.join(reasons)
        out.append(p)
    return out


def run_entry(report_id, drafts, date, model_version, prompt_version):
    """A drafts.yaml run with every draft pending, keeping each draft's fields."""
    entry = review_assist.run_record(TASK, drafts, 'DRF', date, model_version, prompt_version)
    entry['prompt'] = PROMPT
    entry['report'] = report_id
    for it, d in zip(entry['items'], drafts):
        f = d['fields']
        it['draft'] = {'technique': f.get('TECHNIQUE'), 'severity': f.get('SEVERITY'), 'search': f.get('SEARCH'),
                       'fires_on': f.get('FIRES ON'), 'quiet_on': f.get('QUIET ON')}
    return entry


def check(path=os.path.join(HERE, 'drafts.yaml'), det_dir=DET_DIR, **kw):
    """The errors in the drafting record and the rules drafted from it."""
    rec = yaml.safe_load(open(path, encoding='utf-8')) or {}
    dets = detections(det_dir)
    items = {it['id']: it for r in rec.get('runs') or [] for it in r.get('items') or []}

    def applied(it):
        # An accepted draft became a rule that names it, through a merge request.
        if not re.search(r'!\d+', str(it.get('change'))):
            return 'names no merge request for its change'
        d = dets.get(it.get('rule'))
        if not d or d.get('drafted_from') != it['id']:
            return f"names rule {it.get('rule')}, which does not exist or does not carry drafted_from: {it['id']}"
        return None

    errors = review_assist.check_runs(path, TASK, deciders=kw.get('deciders'), applied=applied,
                                      reg=kw.get('reg'), prompts=kw.get('prompts'), today=kw.get('today'))
    for r in rec.get('runs') or []:
        if r.get('prompt') != PROMPT:
            errors.append(f"(1) run {r.get('date')}: runs under {r.get('prompt')}, not {PROMPT}")
        if not r.get('report'):
            errors.append(f"(1) run {r.get('date')}: names no report")
    # (6) A rule that says it was drafted traces to an accepted draft.
    for name, d in dets.items():
        src = d.get('drafted_from')
        if src and (items.get(src) or {}).get('disposition') != 'accepted':
            errors.append(f'(6) {name}: says it was drafted from {src}, which no analyst accepted')
    return errors


def security_team():
    """The people who may accept a draft: the ISSM and the ISSOs, whose appointments are in force."""
    return review_assist.holders('ISSM') | review_assist.holders('ISSO')


if __name__ == '__main__':
    if '--plan' in sys.argv and len(sys.argv) == 4:
        text = open(sys.argv[2], encoding='utf-8').read()
        bodies = review_assist.request(TASK, records(text, sys.argv[3]), prompt_file='rule-drafting.md')
        print(f'{len(bodies)} request(s) for report {sys.argv[3]}, the largest {max(len(json.dumps(b)) for b in bodies)} characters')
    elif '--check' in sys.argv:
        a = [x for x in sys.argv[1:] if x != '--check']
        errs = check(*(a[:1] or [os.path.join(HERE, 'drafts.yaml')]), *(a[1:2] or [DET_DIR]), deciders=security_team())
        if errs:
            sys.exit('Rule drafting:\n  ' + '\n  '.join(errs))
        rec = yaml.safe_load(open(os.path.join(HERE, 'drafts.yaml'), encoding='utf-8')) or {}
        print(f"Rule drafting: {len(rec.get('runs') or [])} runs, every accepted draft a rule that names it, and every drafted rule accepted")
    else:
        sys.exit(__doc__)
