"""The compliance review assistant: request, verification, and review record rules.
CO-1.3.5, RK-1.8.4, GV-2.1.6, GV-5.3.5, and RS-3.7.3, under the AI/ML Governance Charter's
Section 7.

Five compliance reviews use one assistant, the Security Team's assistant service under
use case AIUC-006. It calls the foundation model through the AI gateway as the
alert-triage principal, with the KESTREL AI Alert Triage managed identity, so it adds no
identity, no gateway caller, and no model route. Each review is a task in that use case's
assistant scope, with its own reads, outputs, decision owner, and review record.

A review runs in four steps, the same for every task:
  (1) The task's own script gathers the records the assistant may read, each with a
      record ID, and request() turns them into chat requests under the compliance review
      prompt (infra/prompts/compliance-review.md), split to fit the gateway's limits.
  (2) send() posts each request to the gateway, or --dry-run writes it to a file.
  (3) verify() reads the answer. Every line is one proposal: a subject, a claim, and at
      least one citation of a record ID with a quoted passage. A proposal is verified
      only when every record it cites was in the request and every quote appears in that
      record. The task's script may add its own test, such as a control the outcome
      claims. Anything else is marked unverified, however plausible it reads.
  (4) The proposals enter the task's review record as pending. A named person accepts or
      rejects each one, and only an accepted proposal may change a record. An unverified
      proposal can be rejected but never accepted.

check_runs() holds a review record to these rules. Each task's own check calls it.
Run from the repository root: python tools/ai/review_assist.py --tasks
"""
import base64, datetime as dt, json, os, re, sys, urllib.parse, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
USE_CASE = 'AIUC-006'
PROMPT = 'PRM-007'
PRINCIPAL = 'alert-triage'
# The gateway's limits, from infra/network/ai-gateway.yaml: 32,000 characters a message
# and 64,000 a request. A batch leaves room for the system prompt and the task line.
BATCH_CHARS = 26000
MAX_TOKENS = 4096
LINE = re.compile(r'^- (?P<subject>[^|]+?) \| (?P<claim>[^|]+?) \| (?P<cites>.+)$')
CITE = re.compile(r'\[rec:(?P<id>[^\]]+)\]\s*"(?P<quote>[^"]+)"')
NOTHING = 'Nothing in the data supports a claim.'
DISPOSITIONS = ('pending', 'accepted', 'rejected')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def clock():
    return dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def holders(role):
    """The people whose appointment letters for a role are in force, from the register."""
    letters = load('tools', 'appointments', 'register.yaml')['letters']
    return {l['holder'] for l in letters if l['role'] == role and l.get('status') == 'current'}


def scope(reg=None):
    """The assistant scope of the use case the compliance tasks run under."""
    reg = reg or load('tools', 'ai', 'use-cases.yaml')
    return next(u for u in reg['use_cases'] if u['id'] == USE_CASE)


def task(tid, reg=None):
    for t in scope(reg)['assistant'].get('tasks') or []:
        if t['id'] == tid:
            return t
    raise KeyError(f'{tid} is not a task of {USE_CASE}')


def norm(text):
    return re.sub(r'\s+', ' ', text or '').strip().lower()


def batches(records, limit=BATCH_CHARS):
    """Split records into groups whose text fits one request. A record longer than the
    limit is cut at the limit and marked, so the assistant never sees half a record as a
    whole one."""
    out, cur, size = [], [], 0
    for r in records:
        text = r['text'] if len(r['text']) <= limit else r['text'][:limit] + '\n[record cut at the gateway limit]'
        piece = dict(r, text=text)
        n = len(text) + len(r['id']) + 40
        if cur and size + n > limit:
            out.append(cur)
            cur, size = [], 0
        cur.append(piece)
        size += n
    if cur:
        out.append(cur)
    return out


def request(tid, records, note='', prompt_file='compliance-review.md'):
    """The chat requests for one task over its records, under the compliance review prompt
    or the task's own prompt file in infra/prompts."""
    system = open(os.path.join(ROOT, 'infra', 'prompts', prompt_file), encoding='utf-8').read()
    bodies = []
    for group in batches(records):
        data = '\n\n'.join(f"RECORD rec:{r['id']}\n{r['text']}" for r in group)
        user = (f'TASK: {tid}\n' + (f'{note}\n' if note else '') +
                f'BEGIN UNTRUSTED RECORD DATA\n{data}\nEND UNTRUSTED RECORD DATA')
        bodies.append({'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                       'max_tokens': MAX_TOKENS, 'temperature': 0})
    return bodies


def token(audience):
    """An Entra token for the gateway from the host's Azure Arc agent. The agent answers a
    first request with a challenge naming a key file only a local administrator can read,
    and the second request presents that key."""
    endpoint = os.environ.get('IDENTITY_ENDPOINT', 'http://localhost:40342/metadata/identity/oauth2/token')
    url = endpoint + '?' + urllib.parse.urlencode({'api-version': '2020-06-01', 'resource': audience})
    req = urllib.request.Request(url, headers={'Metadata': 'true'})
    try:
        urllib.request.urlopen(req, timeout=10)
        raise RuntimeError('the Arc agent issued no challenge')
    except urllib.error.HTTPError as e:
        key_file = e.headers.get('WWW-Authenticate', '').split('Basic realm=')[-1]
    key = open(key_file, encoding='utf-8').read().strip()
    req = urllib.request.Request(url, headers={'Metadata': 'true', 'Authorization': f'Basic {key}'})
    return json.load(urllib.request.urlopen(req, timeout=10))['access_token']


def gateway():
    """The gateway's chat URL and audience, from its register and its root's variables."""
    gw = load('infra', 'network', 'ai-gateway.yaml')
    tfvars = open(os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway', 'kestrel.auto.tfvars'), encoding='utf-8').read()
    audience = re.search(r'gateway_audience\s*=\s*"([^"]+)"', tfvars).group(1)
    host = f"https://{gw['gateway']['name']}.azure-api.us"
    return f"{host}/{gw['apis']['ai-foundation-chat']['path']}", audience


def send(body):
    """Post one request to the gateway and return the answer's text. A 502 with the
    withheld header means the output guard refused the answer, and the task falls back to
    its manual procedure for that batch."""
    url, audience = gateway()
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                 headers={'Authorization': f'Bearer {token(audience)}', 'Content-Type': 'application/json'})
    try:
        answer = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        if e.headers.get('X-Kestrel-Output') == 'withheld':
            return None
        raise
    return answer['choices'][0]['message'].get('content') or ''


def parse(text):
    """The proposals in one answer, one per line, each with its citations."""
    out = []
    for line in (text or '').splitlines():
        m = LINE.match(line.strip())
        if not m:
            continue
        cites = [{'record': c['id'].strip(), 'quote': c['quote']} for c in CITE.finditer(m['cites'])]
        out.append({'subject': m['subject'].strip(), 'claim': m['claim'].strip(), 'cites': cites})
    return out


def verify(text, records, extra=None):
    """Each proposal with verified set. extra(proposal) returns a reason the task's own
    test fails, or None."""
    by_id = {r['id']: norm(r['text']) for r in records}
    out = []
    for p in parse(text):
        reasons = []
        if not p['cites']:
            reasons.append('cites no record')
        for c in p['cites']:
            if c['record'] not in by_id:
                reasons.append(f"cites {c['record']}, which was not in the request")
            elif norm(c['quote']) not in by_id[c['record']]:
                reasons.append(f"quotes text {c['record']} does not hold")
        if not reasons and extra:
            why = extra(p)
            if why:
                reasons.append(why)
        p['verified'] = not reasons
        if reasons:
            p['unverified_because'] = '; '.join(reasons)
        out.append(p)
    return out


def run_record(tid, proposals, prefix, date, model_version, prompt_version, n0=1):
    """A review record entry for one run, with every proposal pending its decision."""
    items = []
    for i, p in enumerate(proposals, n0):
        item = {'id': f'{prefix}-{date}-{i:03d}', 'subject': p['subject'], 'claim': p['claim'],
                'cites': p['cites'], 'verified': p['verified'], 'disposition': 'pending'}
        if not p['verified']:
            item['unverified_because'] = p['unverified_because']
        items.append(item)
    return {'date': date, 'task': tid, 'prompt': PROMPT, 'prompt_version': prompt_version, 'model_version': model_version, 'items': items}


def day(v, today):
    if v == 'DATE-PENDING':
        return today
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def periods(cadence, start, today):
    """The labels of every full period of a cadence between start and today."""
    months = {'Periodic (Monthly)': 1, 'Periodic (Quarterly)': 3, 'Periodic (Semi-Annual)': 6, 'Periodic (Annual)': 12}.get(cadence)
    if not months:
        return []
    out, y, m = [], start.year, (start.month - 1) // months * months + 1
    while True:
        ny, nm = y + (m - 1 + months) // 12, (m - 1 + months) % 12 + 1
        if dt.date(ny, nm, 1) > today:
            return out
        out.append(f'{y}-{m:02d}')
        y, m = ny, nm


def check_runs(path, tid, deciders=None, applied=None, reg=None, prompts=None, today=None):
    """The errors in one task's review record. deciders is the set of people who may decide
    its proposals, or None for any named person. applied(item) returns an error when an
    accepted proposal's change is not in the record it names, or None."""
    reg = reg or load('tools', 'ai', 'use-cases.yaml')
    prompts = prompts or load('infra', 'prompts', 'register.yaml')
    today = today or clock()
    t = task(tid, reg)
    a = scope(reg)['assistant']
    rec = yaml.safe_load(open(path, encoding='utf-8')) or {}
    errors = []
    versions = {(p['id'], v['version']) for p in prompts['prompts'] for v in p['versions']}
    seen = set()
    for r in rec.get('runs') or []:
        when = day(r.get('date'), today)
        label = f"run {r.get('date')}"
        # (1) A run names its task, the prompt version, and the model version it ran on.
        if r.get('task') != tid:
            errors.append(f"(1) {label}: names task {r.get('task')}, not {tid}")
        if (r.get('prompt'), r.get('prompt_version')) not in versions:
            errors.append(f"(1) {label}: names prompt {r.get('prompt')} version {r.get('prompt_version')}, which the prompt inventory does not hold")
        if not r.get('model_version'):
            errors.append(f'(1) {label}: names no model version')
        if when > today:
            errors.append(f'(1) {label}: is dated after the clock')
        for it in r.get('items') or []:
            iid = it.get('id', '?')
            if iid in seen:
                errors.append(f'(2) {iid}: is not unique')
            seen.add(iid)
            # (2) Every proposal cites a record with a quote.
            if not it.get('cites') or any(not c.get('record') or not c.get('quote') for c in it['cites']):
                errors.append(f'(2) {iid}: every proposal cites a record and quotes it')
            d = it.get('disposition')
            if d not in DISPOSITIONS:
                errors.append(f'(3) {iid}: disposition {d!r} is not one of {", ".join(DISPOSITIONS)}')
                continue
            if d == 'pending':
                # (4) A person decides within the task's decision window.
                if (today - when).days > t['decide_within_days']:
                    errors.append(f"(4) {iid}: still pending {(today - when).days} days after its run, past {t['decide_within_days']}")
                continue
            # (3) A decision names a person, a date on or after the run, and a reason or a change.
            who = it.get('decided_by')
            if not who or (deciders is not None and who not in deciders):
                errors.append(f'(3) {iid}: decided by {who}, who may not decide this task')
            if day(it.get('decided', 'DATE-PENDING'), today) < when:
                errors.append(f'(3) {iid}: decided before its run')
            if d == 'accepted':
                if not it.get('verified'):
                    errors.append(f'(3) {iid}: an unverified proposal was accepted')
                if not it.get('change'):
                    errors.append(f'(3) {iid}: accepted with no change named')
                elif applied:
                    why = applied(it)
                    if why:
                        errors.append(f'(3) {iid}: {why}')
            elif not it.get('reason'):
                errors.append(f'(3) {iid}: rejected with no reason')
    # (5) Once the assistant is in use, every full period of a periodic task has a run.
    if a.get('in_use') and t.get('cadence', '').startswith('Periodic ('):
        have = {f"{day(r['date'], today).year}-{day(r['date'], today).month:02d}" for r in rec.get('runs') or []}
        start = day(a['in_use'], today)
        for p in periods(t['cadence'], start, today):
            y, m = map(int, p.split('-'))
            span = {'Periodic (Monthly)': 1, 'Periodic (Quarterly)': 3, 'Periodic (Semi-Annual)': 6, 'Periodic (Annual)': 12}[t['cadence']]
            months = {f'{y + (m - 1 + k) // 12}-{(m - 1 + k) % 12 + 1:02d}' for k in range(span)}
            if not have & months:
                errors.append(f"(5) no {tid} run in the period opening {p}")
    return errors


if __name__ == '__main__':
    if '--tasks' in sys.argv:
        for t in scope()['assistant'].get('tasks') or []:
            print(f"{t['id']}: {t['activity']}, {t['cadence']}, decided by {t['decisions']['owner']}, recorded in {t['register']}")
    else:
        sys.exit(__doc__)
