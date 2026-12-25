"""Draft a declared incident's timeline with the alert triage assistant, for the incident
lead to confirm or correct. RS-2.2.4, under IRP Section 2 and the AI/ML Governance
Charter's Section 7.

The incident lead runs the incident-timeline task once an incident's first result sets are
preserved, and again as more are added. It reads:
  each result set preserved in the incident's folder in the evidence store, as CSV, one
    record per row, so every event cites the row it came from
  the incident record's key, entities, and discovered time
The assistant drafts one entry per event, in time order, under its own prompt (PRM-009),
through the same gateway path, principal, and verification the compliance review tasks
use (tools/ai/review_assist.py). An entry is verified only when its quote is in the row it
cites and its time is the time that row records. An entry that fails either test is kept
as unverified, which the lead reads as a lead to check and never as a finding.

Each entry waits in timelines.yaml until the incident lead confirms it onto the record's
timeline or sets it aside, within the task's window. The analyst still reconstructs the
timeline without the assistant whenever it is unavailable, since the task is Level 3.

Run from the repository root:
  python infra/response/timeline.py --plan OUT.json --incident RECORD.json EXPORT.csv [...]
  python infra/response/timeline.py --send PLAN.json                 (on the triage host)
  python infra/response/timeline.py --check [timelines.yaml]
"""
import csv, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import review_assist as RA  # noqa: E402

TASK = 'incident-timeline'
PROMPT = 'PRM-009'
PROMPT_FILE = os.path.join(ROOT, 'infra', 'prompts', 'incident-timeline.md')
REGISTER = os.path.join(HERE, 'timelines.yaml')
INCIDENT = re.compile(r'(?:INC-\d{4}-\d{4}|SOAR-\d+)')
# The workbench writes every time on one UTC clock (investigation.yaml's timeline macro).
UTC = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z')


def rows(paths):
    """Each preserved row as one record, named for its export and row number."""
    out = []
    for p in paths:
        stem = os.path.splitext(os.path.basename(p))[0]
        with open(p, encoding='utf-8', newline='') as f:
            for i, r in enumerate(csv.DictReader(f), 1):
                text = '\n'.join(f'{k}: {v}' for k, v in r.items() if v not in (None, ''))
                out.append({'id': f'{stem}:{i}', 'text': text})
    return out


def request(incident, recs):
    """The chat requests for one incident, under the timeline prompt."""
    system = open(PROMPT_FILE, encoding='utf-8').read()
    note = (f"Incident {incident['key']}, discovered {incident['discovered']}, "
            f"entities {', '.join(incident.get('entities') or [])}. Each record is one preserved row.")
    bodies = []
    for group in RA.batches(recs):
        data = '\n\n'.join(f"RECORD rec:{r['id']}\n{r['text']}" for r in group)
        user = f'TASK: {TASK}\n{note}\nBEGIN UNTRUSTED RECORD DATA\n{data}\nEND UNTRUSTED RECORD DATA'
        bodies.append({'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                       'max_tokens': RA.MAX_TOKENS, 'temperature': 0})
    return bodies


def extra(recs):
    """The task's own test: an entry's time is a UTC time its cited row records."""
    text = {r['id']: r['text'] for r in recs}

    def test(p):
        when = p['subject'].strip()
        if not UTC.fullmatch(when):
            return f'its time {when!r} is not a UTC time'
        if any(when not in text.get(c['record'], '') for c in p['cites']):
            return 'its time is not the time its row records'
        return None
    return test


def ordered(entries):
    """The draft in time order, since a gateway batch may answer out of order."""
    return sorted(entries, key=lambda p: p['subject'])


def check(path=REGISTER, **kw):
    errors = RA.check_runs(path, TASK, **kw)
    for r in (yaml.safe_load(open(path, encoding='utf-8')) or {}).get('runs') or []:
        # (6) A run names its incident and the timeline prompt.
        if not INCIDENT.fullmatch(str(r.get('incident', ''))):
            errors.append(f"(6) run {r.get('date')}: names no incident record")
        if r.get('prompt') != PROMPT:
            errors.append(f"(6) run {r.get('date')}: ran under {r.get('prompt')}, not {PROMPT}")
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    if '--check' in argv:
        path = next((a for a in argv if a.endswith('.yaml')), REGISTER)
        errs = check(path)
        if errs:
            sys.exit('Incident timeline check failed:\n  ' + '\n  '.join(errs))
        runs = yaml.safe_load(open(path, encoding='utf-8')).get('runs') or []
        print(f'Incident timelines: {len(runs)} assistant runs, every entry decided by the incident lead within its window')
    elif '--plan' in argv:
        inc = json.load(open(argv[argv.index('--incident') + 1], encoding='utf-8'))
        exports = [a for a in argv if a.endswith('.csv')]
        recs = rows(exports)
        json.dump({'task': TASK, 'incident': inc, 'records': recs, 'requests': request(inc, recs)},
                  open(argv[argv.index('--plan') + 1], 'w', encoding='utf-8'), indent=1)
        print(f"{len(recs)} preserved rows from {len(exports)} exports, written to {argv[argv.index('--plan') + 1]}")
    elif '--send' in argv:
        plan = json.load(open(argv[-1], encoding='utf-8'))
        test, out = extra(plan['records']), []
        for b in plan['requests']:
            text = RA.send(b)
            if text is None:
                sys.exit('the output guard withheld the answer, so the analyst builds the timeline from the workbench')
            out += RA.verify(text, plan['records'], test)
        run = RA.run_record(TASK, ordered(out), 'TL', RA.clock().isoformat(), RA.scope()['runs_on']['foundation'], 1)
        run.update(prompt=PROMPT, incident=plan['incident']['key'])
        print(yaml.safe_dump({'runs': [run]}, sort_keys=False, allow_unicode=True))
    else:
        sys.exit(__doc__)
