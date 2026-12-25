"""The alert triage assistant in the triage path. DE-3.1.6, under automation.yaml's
ai_triage block and the AI/ML Governance Charter's Section 7.

The urgent and standard triage playbooks call the alert triage service once a finding's
triage request is open, and the service runs summarize() on the finding's SOAR container.
The assistant's scope is the AIUC-006 scope in tools/ai/use-cases.yaml. It may do three
things, and nothing else:
  summarize  the finding and the events SOAR attached to it
  correlate  the other findings the triage playbooks joined to the same record
  recommend  one search the analyst could run next
It never closes, suppresses, re-rates, declares, or acts. Every claim must cite an event
on the container, as [evt:ID], and citations.py marks a claim with no such citation
unverified before the analyst reads it. Each cited event is listed under the note with its
SOAR artifact, so the analyst can open the record behind any claim before acting on it.

A summary runs in four steps:
  (1) gate() confirms the assistant may run: its scope sets in_use, and a certified
      use-case record in tools/ai/certification.yaml names its use case. Until
      both hold, the playbook step returns not-in-use and the analyst triages unaided.
  (2) request() builds one chat request under the triage prompt (PRM-001). It drops any
      field or value that looks like a credential or key, since CCSD row 12 and 13 data
      may never reach the model, and stops adding events at the gateway's size limit.
  (3) review_assist.send() posts it through the AI gateway as the alert-triage principal.
      A 502 from the output guard means the summary was withheld.
  (4) note() drops any line that recommends a decision the analyst keeps, marks uncited
      claims, and lists the sources.

Run from the repository root:
    python infra/splunk/triage.py --status
    python infra/splunk/triage.py plan CONTAINER.json
    python infra/splunk/triage.py summarize CONTAINER.json
CONTAINER.json is the container SOAR passes: {"id", "name", "severity", "fields",
"artifacts": [{"id", "name", "cef"}], "related": [{"id", "name", "severity", "fields"}]}.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
import citations  # noqa: E402
import review_assist  # noqa: E402

USE_CASE = 'AIUC-006'
PROMPT = 'PRM-001'
# A field name or value the model may never receive: credentials and key material.
WITHHELD_KEY = re.compile(r'(?i)(pass(word|wd)?|secret|token|api[_-]?key|private[_-]?key|credential|cookie|authorization|session[_-]?key)')
WITHHELD_VALUE = re.compile(r'(?i)(-----BEGIN [A-Z ]*PRIVATE KEY|\bbearer\s+\S{20,}|\bAKIA[0-9A-Z]{16}\b)')
# A line that recommends a decision the analyst keeps, which the note never shows.
DECISION = re.compile(r'(?i)\b(close|closing|suppress|suppressing|dismiss|downgrade|lower|raise|escalate|declare|contain|isolate|disable)\b'
                      r'.{0,40}\b(finding|alert|severity|incident|host|account)\b')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def config():
    return load('infra', 'splunk', 'automation.yaml')['ai_triage']


def gate(reg=None, cert=None):
    """(True, why) when the assistant may summarize, or (False, why not)."""
    reg = reg or load('tools', 'ai', 'use-cases.yaml')
    cert = cert or load('tools', 'ai', 'certification.yaml')
    scope = next(u for u in reg['use_cases'] if u['id'] == USE_CASE)['assistant']
    if not scope.get('in_use'):
        return False, f'{USE_CASE} is not in use, so the analyst triages from the finding under IRP Section 2'
    for c in cert.get('candidates') or []:
        if USE_CASE in ((c.get('candidate') or {}).get('use_cases') or []) and c.get('status') == 'certified':
            return True, f"{USE_CASE} in use since {scope['in_use']}, certified under {c.get('id')}"
    return False, f'{USE_CASE} has no Certification to Field decision, so it may not enter the triage path'


def clean(fields, path=''):
    """The fields with every credential-shaped key or value dropped, and what was dropped."""
    dropped = []

    def walk(v, p):
        if isinstance(v, dict):
            out = {}
            for k, x in v.items():
                if WITHHELD_KEY.search(str(k)):
                    dropped.append(f'{p}{k}')
                else:
                    out[k] = walk(x, f'{p}{k}.')
            return out
        if isinstance(v, list):
            return [walk(x, p) for x in v]
        if isinstance(v, str) and WITHHELD_VALUE.search(v):
            dropped.append(p.rstrip('.') or 'value')
            return '[withheld]'
        return v
    return walk(fields or {}, path), dropped


def request(container, limit=review_assist.BATCH_CHARS):
    """The chat request for one container, the event IDs it carries, and what it withheld."""
    system = open(os.path.join(ROOT, 'infra', 'prompts', config()['prompt_file']), encoding='utf-8').read()
    withheld = []
    fields, d = clean(container.get('fields'))
    withheld += d
    parts = [f"FINDING {container.get('name')} severity {container.get('severity')}\n{json.dumps(fields, sort_keys=True)}"]
    size, sent, left = len(parts[0]), [], 0
    for a in container.get('artifacts') or []:
        cef, d = clean(a.get('cef'), f"evt:{a['id']}.")
        withheld += d
        piece = f"EVENT evt:{a['id']} {a.get('name', '')}\n{json.dumps(cef, sort_keys=True)}"
        if size + len(piece) > limit:
            left += 1
            continue
        parts.append(piece)
        sent.append(str(a['id']))
        size += len(piece)
    if left:
        parts.append(f'[{left} events left out at the gateway limit]')
    for r in container.get('related') or []:
        rf, d = clean(r.get('fields'))
        withheld += d
        piece = f"RELATED FINDING {r.get('id')} {r.get('name')} severity {r.get('severity')}\n{json.dumps(rf, sort_keys=True)}"
        if size + len(piece) <= limit:
            parts.append(piece)
            size += len(piece)
    user = 'BEGIN UNTRUSTED FINDING DATA\n' + '\n\n'.join(parts) + '\nEND UNTRUSTED FINDING DATA'
    body = {'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
            'max_tokens': config()['max_tokens'], 'temperature': 0}
    return body, sent, withheld


def note(summary, sent, container_id):
    """The note the playbook attaches: decision lines dropped, uncited claims marked, and
    each cited event listed with its SOAR artifact."""
    kept, held = [], 0
    for line in (summary or '').splitlines():
        if line.startswith('- ') and DECISION.search(line):
            held += 1
            continue
        kept.append(line)
    if held:
        kept.append(f'({held} line{"s" if held > 1 else ""} recommending a decision the analyst keeps was left out.)')
    text, unverified = citations.mark('\n'.join(kept), sent)
    cited = sorted({c.strip()[4:] for m in citations.CITE.finditer(text) for c in m.group(1).split(',')} & set(sent))
    if cited:
        text += '\n\nSources:\n' + '\n'.join(f'- evt:{e}, artifact {e} on container {container_id}' for e in cited)
    return text, unverified, held


def prompt_version():
    p = next(p for p in load('infra', 'prompts', 'register.yaml')['prompts'] if p['id'] == PROMPT)
    return max(v['version'] for v in p['versions'])


def summarize(container, send=review_assist.send, reg=None, cert=None):
    """What the playbook step attaches to the container and its triage request."""
    ok, why = gate(reg, cert)
    if not ok:
        return {'status': 'not-in-use', 'reason': why}
    body, sent, withheld = request(container)
    answer = send(body)
    base = {'prompt': PROMPT, 'prompt_version': prompt_version(), 'events_sent': len(sent), 'withheld_fields': withheld}
    if answer is None:
        return dict(base, status='withheld', reason='The AI gateway output guard withheld the summary, so the analyst triages from the finding')
    text, unverified, held = note(answer, sent, container.get('id'))
    return dict(base, status='summarized', note=text, unverified=unverified, decision_lines_dropped=held,
                tag='ai-unverified' if unverified else 'ai-summarized')


if __name__ == '__main__':
    if '--status' in sys.argv:
        print(gate()[1])
    elif len(sys.argv) == 3 and sys.argv[1] in ('plan', 'summarize'):
        c = json.load(open(sys.argv[2], encoding='utf-8'))
        if sys.argv[1] == 'plan':
            body, sent, withheld = request(c)
            print(json.dumps({'events_sent': sent, 'withheld': withheld, 'chars': len(body['messages'][1]['content'])}, indent=2))
        else:
            print(json.dumps(summarize(c), indent=2))
    else:
        sys.exit(__doc__)
