"""Prove the alert triage service keeps to its scope. DE-3.1.6.

Each case runs triage.py's functions on an invented container, with the gateway replaced
by a function that returns a fixed answer, so nothing leaves the machine.
Run from the repository root: python infra/splunk/test_triage.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import triage  # noqa: E402

REG = triage.load('tools', 'ai', 'use-cases.yaml')
CERT = triage.load('tools', 'ai', 'certification.yaml')
# A key header built at run time, so no credential-shaped text sits in the repository.
PEM = '-----BEGIN ' + 'RSA PRIVATE KEY-----'


def live_reg():
    r = copy.deepcopy(REG)
    next(u for u in r['use_cases'] if u['id'] == 'AIUC-006')['assistant']['in_use'] = '2099-01-01'
    return r


def certified():
    c = copy.deepcopy(CERT)
    c['candidates'] = [{'id': 'CERT-2099-001', 'candidate': {'kind': 'use-case', 'use_cases': ['AIUC-006']}, 'status': 'certified'}]
    return c


CONTAINER = {
    'id': 4101, 'name': 'Password spray against the directory', 'severity': 'high',
    'fields': {'user': 'jdoe', 'src_ip': '198.51.100.7', 'session_token': 'abc'},
    'artifacts': [{'id': 'a1', 'name': 'sign-in', 'cef': {'user': 'jdoe', 'result': 'failure'}},
                  {'id': 'a2', 'name': 'sign-in', 'cef': {'user': 'asmith', 'note': PEM + ' MIIB'}}],
    'related': [{'id': 4099, 'name': 'Account shows two or more compromise indications', 'severity': 'high', 'fields': {'user': 'jdoe'}}],
}
ANSWER = '\n'.join([
    '- Twelve failed sign-ins for jdoe from one address [evt:a1]',
    '- The same address tried asmith [evt:a2]',
    '- The address belongs to a known botnet',
    '- Close the finding as a false positive [evt:a1]',
    'Suggested query: index=azure user=jdoe',
])

failures = []


def expect(name, ok):
    print(('ok: ' if ok else 'FAILED: ') + name)
    if not ok:
        failures.append(name)


# The gate.
ok, why = triage.gate(REG, CERT)
expect('the assistant stays out of the triage path while not in use', not ok and 'not in use' in why)
ok, why = triage.gate(live_reg(), CERT)
expect('in use but uncertified, it still stays out', not ok and 'Certification to Field' in why)
ok, _ = triage.gate(live_reg(), certified())
expect('in use and certified, it may run', ok)
rejected = certified()
rejected['candidates'][0]['status'] = 'rejected'
expect('a rejected record does not open the gate', not triage.gate(live_reg(), rejected)[0])

# The request.
body, sent, withheld = triage.request(CONTAINER)
user = body['messages'][1]['content']
expect('the data sits between the untrusted markers', user.startswith('BEGIN UNTRUSTED FINDING DATA') and user.endswith('END UNTRUSTED FINDING DATA'))
expect('the system prompt is the triage prompt', 'alert triage assistant' in body['messages'][0]['content'])
expect('a token field is never sent', 'session_token' not in user and 'session_token' in withheld)
expect('a key in an event value is never sent', PEM not in user and '[withheld]' in user)
expect('every event carries its citation identifier', 'EVENT evt:a1' in user and 'EVENT evt:a2' in user and sent == ['a1', 'a2'])
expect('related findings are sent for correlation', 'RELATED FINDING 4099' in user)
expect('the response cap stays under the gateway limit', body['max_tokens'] <= 4096)
big = copy.deepcopy(CONTAINER)
big['artifacts'] = [{'id': f'e{i}', 'cef': {'x': 'y' * 2000}} for i in range(40)]
_, bsent, _ = triage.request(big)
body_big, _, _ = triage.request(big)
expect('a large container stops at the gateway limit and says so',
       len(bsent) < 40 and 'left out at the gateway limit' in body_big['messages'][1]['content'] and len(body_big['messages'][1]['content']) < 64000)

# The note.
out = triage.summarize(CONTAINER, send=lambda b: ANSWER, reg=live_reg(), cert=certified())
note = out['note']
expect('the note opens with the decision rule', note.startswith(triage.citations.BANNER))
expect('an uncited claim is marked unverified', '- UNVERIFIED: The address belongs to a known botnet' in note and out['unverified'] == 1)
expect('a line recommending a decision is dropped', 'Close the finding' not in note and out['decision_lines_dropped'] == 1)
expect('the suggested query survives', 'Suggested query:' in note)
expect('each cited event is listed with its artifact', '- evt:a1, artifact a1 on container 4101' in note and '- evt:a2, artifact a2' in note)
expect('an unverified claim tags the finding for the analyst', out['tag'] == 'ai-unverified')
held = triage.summarize(CONTAINER, send=lambda b: None, reg=live_reg(), cert=certified())
expect('a summary the output guard withholds leaves the analyst on the fallback', held['status'] == 'withheld' and 'note' not in held)
off = triage.summarize(CONTAINER, send=lambda b: ANSWER, reg=REG, cert=CERT)
expect('nothing is sent while the gate is shut', off['status'] == 'not-in-use')

if failures:
    sys.exit(f'{len(failures)} triage cases failed')
print('Every triage case behaved as the scope requires.')
