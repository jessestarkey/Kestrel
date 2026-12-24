"""Prove the coding agent's two security tasks send only what their scopes allow and keep
only answers that cite their sources. AP-2.1.2 and AP-2.10.3.

The gateway is a fake transport, so the test needs no network and no token.
Run from the repository root: python infra/coding-agent/test_security_tasks.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import completion  # noqa: E402
import security_assist as SA  # noqa: E402
import adversarial_analysis as AA  # noqa: E402

failures, sent = [], []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


def gateway(answer):
    def t(url, body, headers):
        sent.append((url, body, headers))
        return {'choices': [{'message': {'content': answer}}]}
    return t


def down(url, body, headers):
    raise OSError('the gateway refused the call')


TOKEN = lambda: 'notional-test-token'  # noqa: E731
F = {'rule': 'python:S3649', 'message': 'Build the query with parameters', 'path': 'app/db.py'}
LINES = ['def find(q):', '    cur.execute("SELECT * FROM t WHERE n = \'%s\'" % q)', '    return cur.fetchall()']
GOOD = ('Rule: python:S3649\nReason: A bound parameter keeps the input out of the query text.\n'
        '--- a/app/db.py\n+++ b/app/db.py\n@@ -11,2 +11,2 @@\n def find(q):\n-    old\n+    new\n')


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    return False


# AP-2.1.2.
r = SA.suggest(F, LINES, 10, 'oid-dev1', TOKEN, gateway(GOOD))
url, body, headers = sent[-1]
expect('the call goes to the AI gateway endpoint config.toml names', url.startswith('https://apim-kestrel-ai.') and 'api-version=' in url)
expect('the call carries the broker token and the developer, never a key', headers['Authorization'] == 'Bearer notional-test-token'
       and headers['X-Kestrel-User'] == 'oid-dev1' and not any('key' in h.lower() for h in headers))
expect('the code is marked untrusted', 'BEGIN UNTRUSTED CODE DATA' in body['messages'][1]['content'])
expect('a good answer returns the rule, reason, and patch', r['rule'] == 'python:S3649' and r['patch'].startswith('---'))
n = len(sent)
expect('a secret finding never reaches the model', raises(lambda: SA.suggest(dict(F, rule='secrets:S6290'), LINES, 10, 'u', TOKEN, gateway(GOOD)), SA.Refused) and len(sent) == n)
expect('a window wider than the register allows is refused', raises(lambda: SA.suggest(F, ['x'] * 41, 1, 'u', TOKEN, gateway(GOOD)), SA.Refused))
expect('an answer citing another rule is refused', raises(lambda: SA.suggest(F, LINES, 10, 'u', TOKEN, gateway(GOOD.replace('python:S3649', 'python:S1234'))), SA.Refused))
expect('a patch outside the lines sent is refused', raises(lambda: SA.suggest(F, LINES, 10, 'u', TOKEN, gateway(GOOD.replace('@@ -11,2', '@@ -40,2'))), SA.Refused))
expect('a gateway failure falls back rather than answering', raises(lambda: SA.suggest(F, LINES, 10, 'u', TOKEN, down), completion.Unavailable))

# AP-2.10.3.
CH = {'app/auth/tokens.py': {40: 'if aud in allowed:', 41: '    return claims'}}
ANS = ('AI-1 AR-1 app/auth/tokens.py:40 The audience list may accept a token minted for another service.\n'
       'AI-2 AR-1 app/auth/other.py:3 A line the change never touched.\n'
       'AI-3 AR-4 app/auth/tokens.py:41 A criterion the change did not match.\n'
       'This change looks safe to merge.\n')
kept, dropped = AA.analyze(CH, ['AR-1'], 'oid-rev', TOKEN, gateway(ANS))
expect('a lead citing a matched criterion and a changed line is kept', [k['id'] for k in kept] == ['AI-1'])
expect('every other line is dropped and counted', dropped == 3)
expect('the change is marked untrusted', 'BEGIN UNTRUSTED CHANGE DATA' in sent[-1][1]['messages'][1]['content'])
expect('the note says it is not the review', 'It is not the review' in AA.note(kept, dropped))
expect('a change that matched nothing gets no analysis', raises(lambda: AA.analyze(CH, [], 'u', TOKEN, gateway(ANS)), ValueError))
if failures:
    sys.exit(f'{len(failures)} cases wrong')
print('the code security assistant and the adversarial analysis assistant stay inside their scopes')
