"""Check the AI assistants KESTREL's security functions rely on. GV-4.7.1 to GV-4.7.4.

The rules, from the GV-4.7 design and the AI/ML Governance Charter's Section 7:
  (1) Every current use case the ISSM sponsors, which is how the charter marks a security
      use case, carries an assistant scope, and only current use cases carry one. A use
      case whose agent also serves a security function, such as the coding agent's
      security tasks, lists one scope per function under assistants, held to the same rules.
  (2) The scope states what the assistant reads and produces, what it may never do, and
      the person who keeps each decision. It may never close, suppress, or approve, and
      every claim it makes must cite its source record, as the responsible AI policy's
      commitment on security assistance requires.
  (3) The assistant sends its model only CCSD rows the vendor API register permits for its
      use case, never a prohibited row, and runs on a model its use case names.
  (4) Its fallback names a procedure. An assistant in use exercised the fallback within a
      year, and one not yet in use has an exercise due that has not passed.
  (5) Sampling is quarterly, at least 50 outputs, with both thresholds set. An assistant
      in use has a sample for every quarter since it entered use, drawn on the model
      version it runs. A sample over either threshold names the board decision that
      withdrew the assistant.
  (6) Each task an assistant runs for another security function, such as the compliance
      review tasks, names its SIP activity, what it reads and produces, and who decides
      its proposals. It never closes, suppresses, or approves, sends only CCSD rows its
      assistant's boundary names, and names its cadence, decision window, review record,
      and manual fallback.

Run from the repository root: python tools/ai/check_assistants.py [use-cases.yaml [assistant-samples.yaml]]
"""
import datetime, json, os, sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'ai')
# build.py imports this module with its own flags, so only plain arguments are paths.
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')] if os.path.basename(sys.argv[0]) == 'check_assistants.py' else []
REG = ARGS[0] if ARGS else os.path.join(HERE, 'use-cases.yaml')
SAMPLES = ARGS[1] if len(ARGS) > 1 else os.path.join(HERE, 'assistant-samples.yaml')
FORBIDDEN = ('close', 'suppress', 'approve')


def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def quarter(d):
    return f'{d.year}-Q{(d.month - 1) // 3 + 1}'


def rates(sample):
    """The miss and unsupported rates of one sample, in percent."""
    items = sample.get('items') or []
    n = len(items) or 1
    return 100 * sum(bool(i.get('missed')) for i in items) / n, 100 * sum(bool(i.get('unsupported')) for i in items) / n


def scopes(u):
    """A use case's assistant scopes, the single assistant and any listed under assistants."""
    return ([u['assistant']] if u.get('assistant') else []) + list(u.get('assistants') or [])


def table(reg=None):
    """The charter's Section 7 table, one row per assistant."""
    reg = reg or load(REG)
    rows = ['| Assistant | Use case | May read | May produce | Never | Decisions a person keeps | Model and data boundary | Fallback |',
            '|---|---|---|---|---|---|---|---|']
    for u in reg['use_cases']:
        for a in (scopes(u) if u['status'] != 'retired' else []):
            b = a['boundary']
            cap = lambda items: (lambda s: s[0].upper() + s[1:])(', '.join(items))
            rows.append(f"| {a.get('name', u['name'])} | {u['id']}, decided under {u.get('decision')} | {cap(a['reads'])} | {cap(a['produces'])} | "
                        f"{cap(a['may_not'])} | {cap(a['decisions']['kept'])}, by {a['decisions']['owner']} | "
                        f"{b['accredited']}, receiving CCSD row {', '.join(str(r) for r in b['ccsd_rows'])} and never {', '.join(b['never'])} | {a['fallback']['procedure']} |")
    return rows


def check():
    reg, samples = load(REG), load(SAMPLES).get('samples') or []
    apis = load(os.path.join(HERE, 'vendor-apis.yaml'))['apis']
    principles = load(os.path.join(HERE, 'principles.yaml'))
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = []
    current = {u['id']: u for u in reg['use_cases'] if u['status'] != 'retired'}

    # (1)
    for u in reg['use_cases']:
        if u['status'] != 'retired' and u.get('sponsor') == 'ISSM' and not scopes(u):
            errors.append(f"(1) {u['id']} is a security use case with no assistant scope")
        if u['status'] == 'retired' and scopes(u):
            errors.append(f"(1) {u['id']} is retired but still carries an assistant scope")

    rule = any('never makes or approves' in c['commitment'] and 'source record' in c['commitment'] for c in principles['commitments'])
    if not rule:
        errors.append('(2) the responsible AI policy no longer carries the decision rule for security assistance')
    for cid, u in current.items():
        for a in scopes(u):
            # A listed scope is named in its errors, and its samples carry its name too.
            uid = f"{cid} {a['name']}" if a.get('name') and u.get('assistants') else cid
            # (2)
            if not a.get('reads') or not a.get('produces') or not a.get('function'):
                errors.append(f'(2) {uid}: the scope states the function, what the assistant reads, and what it produces')
            never = ' '.join(a.get('may_not') or [])
            for verb in FORBIDDEN:
                if verb not in never:
                    errors.append(f'(2) {uid}: the scope does not forbid the assistant to {verb}')
            d = a.get('decisions') or {}
            if not d.get('owner') or not d.get('kept'):
                errors.append(f'(2) {uid}: the scope names the person who keeps each decision')
            if 'cite' not in (a.get('citation') or ''):
                errors.append(f'(2) {uid}: the scope requires every claim to cite its source record')
            # (3)
            b = a.get('boundary') or {}
            if b.get('model') not in (u.get('models') or []):
                errors.append(f"(3) {uid}: the assistant's model {b.get('model')} is not one its use case names")
            permitted = {p['row'] for api in apis for p in api['permitted'] if cid in p['use_cases']}
            prohibited = {r for api in apis for r in api['prohibited']}
            rows = set(b.get('ccsd_rows') or [])
            if not rows or rows - permitted or rows & prohibited:
                errors.append(f'(3) {uid}: sends CCSD rows {sorted(rows)}, but the vendor API register permits only {sorted(permitted)} for it')
            if not any('IL6' in n for n in b.get('never') or []) or not b.get('accredited'):
                errors.append(f'(3) {uid}: the boundary names the model accreditation and excludes everything from the IL6 side')
            # (4)
            f = a.get('fallback') or {}
            if not f.get('procedure'):
                errors.append(f'(4) {uid}: the fallback names a manual procedure')
            if a.get('in_use'):
                if not f.get('exercised') or (clock - day(f['exercised'])).days > 365:
                    errors.append(f'(4) {uid}: an assistant in use exercised its fallback within the last year')
            elif not f.get('exercise_due') or day(f['exercise_due']) < clock:
                errors.append(f'(4) {uid}: an assistant not yet in use has a fallback exercise due that has not passed')
            # (5)
            s = a.get('sampling') or {}
            if s.get('cadence') != 'Periodic (Quarterly)' or (s.get('sample') or 0) < 50 or not s.get('miss_max_pct') or not s.get('unsupported_max_pct'):
                errors.append(f'(5) {uid}: sampling is quarterly, at least 50 outputs, with a miss and an unsupported threshold')
                continue
            mine = [x for x in samples if x.get('use_case') == cid and x.get('scope', a.get('name')) == a.get('name')]
            if a.get('in_use'):
                # in_use is the date the assistant entered use. Every full quarter since needs a sample.
                start = day(a['in_use'])
                q, d = [], datetime.date(start.year, (start.month - 1) // 3 * 3 + 1, 1)
                while d <= clock:
                    q.append(quarter(d))
                    m = d.month + 3
                    d = datetime.date(d.year + (m - 1) // 12, (m - 1) % 12 + 1, 1)
                for want in q[:-1]:
                    if not any(x.get('quarter') == want and not x.get('not_in_use') for x in mine):
                        errors.append(f'(5) {uid}: no accuracy sample for {want}')
                runs = (u.get('runs_on') or {}).get(b.get('model'))
                latest = max(mine, key=lambda x: str(x.get('drawn')), default=None)
                if latest and latest.get('model_version') != runs:
                    errors.append(f'(5) {uid}: the last sample was drawn on {latest.get("model_version")}, not the version it runs, {runs}')
            for x in mine:
                if x.get('not_in_use'):
                    continue
                if len(x.get('items') or []) < s['sample']:
                    errors.append(f"(5) {uid} {x.get('quarter')}: the sample has fewer than {s['sample']} items")
                miss, unsup = rates(x)
                if (miss > s['miss_max_pct'] or unsup > s['unsupported_max_pct']) and not x.get('withdrawn'):
                    errors.append(f"(5) {uid} {x.get('quarter')}: missed {miss:.0f} percent and asserted unsupported claims in {unsup:.0f} percent, "
                                  'past its threshold, with no withdrawal decision')
    errors += check_tasks(current)
    return errors


def check_tasks(current):
    """(6) Each task an assistant runs for another security function stays inside its
    assistant's scope. It names a SIP activity, its function, what it reads and produces,
    and who decides its proposals. It may never close, suppress, or approve. It sends only
    CCSD rows its assistant's boundary names, runs on a ConMon cadence, gives its decision
    window, and names a review record that exists and a manual fallback. A prompt in the
    prompt inventory under the use case serves the task."""
    prompts = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'prompts', 'register.yaml'), encoding='utf-8'))['prompts']
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['activities']
    cadences = {'Continuous', 'Periodic (Event-Driven)', 'Periodic (Monthly)', 'Periodic (Quarterly)', 'Periodic (Semi-Annual)', 'Periodic (Annual)'}
    errors = []
    for uid, u in current.items():
        a = u.get('assistant') or {}
        rows = set((a.get('boundary') or {}).get('ccsd_rows') or [])
        seen = set()
        for t in a.get('tasks') or []:
            tid = f"{uid} {t.get('id')}"
            if t.get('id') in seen:
                errors.append(f'(6) {tid}: task IDs are unique')
            seen.add(t.get('id'))
            if t.get('activity') not in deps:
                errors.append(f"(6) {tid}: names {t.get('activity')}, which is not a SIP activity")
            if not t.get('function') or not t.get('reads') or not t.get('produces'):
                errors.append(f'(6) {tid}: states its function, what it reads, and what it produces')
            never = ' '.join(t.get('may_not') or [])
            for verb in FORBIDDEN:
                if verb not in never:
                    errors.append(f'(6) {tid}: does not forbid the task to {verb}')
            d = t.get('decisions') or {}
            if not d.get('owner') or not d.get('kept'):
                errors.append(f'(6) {tid}: names the person who decides its proposals and what they keep')
            sent = set(t.get('ccsd_rows') or [])
            if not sent or sent - rows:
                errors.append(f'(6) {tid}: sends CCSD rows {sorted(sent)}, outside its assistant boundary {sorted(rows)}')
            if t.get('cadence') not in cadences or not isinstance(t.get('decide_within_days'), int) or t['decide_within_days'] < 1:
                errors.append(f'(6) {tid}: runs on a ConMon cadence and gives a decision window in days')
            if not t.get('register') or not os.path.exists(os.path.join(ROOT, t['register'])):
                errors.append(f"(6) {tid}: names review record {t.get('register')}, which does not exist")
            if not t.get('fallback'):
                errors.append(f'(6) {tid}: names a manual fallback')
            # A prompt names its tasks as tasks, or a single one as task.
            if not any(p.get('use_case') == uid and t.get('id') in ((p.get('tasks') or []) + [p.get('task')]) for p in prompts):
                errors.append(f'(6) {tid}: no prompt in the prompt inventory serves it')
    return errors


def task_table(reg=None):
    """The charter's Section 7 task table, one row per task an assistant runs."""
    reg = reg or load(REG)
    rows = ['| Task | Activity | Runs | May read | May produce | Decided by | CCSD rows | Review record | Fallback |',
            '|---|---|---|---|---|---|---|---|---|']
    cap = lambda items: (lambda s: s[0].upper() + s[1:])(', '.join(items))
    for u in reg['use_cases']:
        a = u.get('assistant')
        if not a or u['status'] == 'retired':
            continue
        for t in a.get('tasks') or []:
            rows.append(f"| {t['function']} | {t['activity']}, under {u['id']} | {t['cadence']} | {cap(t['reads'])} | {cap(t['produces'])} | "
                        f"{t['decisions']['owner'][0].upper() + t['decisions']['owner'][1:]} | {', '.join(str(r) for r in t['ccsd_rows'])} | "
                        f"[`{t['register']}`](https://github.com/jessestarkey/Kestrel/blob/main/{t['register']}) | {t['fallback']} |")
    return rows


if __name__ == '__main__':
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    n = sum(len(scopes(u)) for u in load(REG)['use_cases'] if u['status'] != 'retired')
    print(f'{n} security assistant(s) scoped, held to the decision rule, inside their data boundary, with a fallback and a quarterly accuracy sample')
