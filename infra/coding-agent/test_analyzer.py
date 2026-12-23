"""Prove the coding agent's analyzer holds sessions to the agent register's limits. ID-3.3.8.

The policy is a fake, and the guard runs on a fake clock, so the test needs no OPA and no
waiting. Every record goes through the shared logging library in test mode, which raises
on any record the schema refuses.
Run from the repository root: python infra/coding-agent/test_analyzer.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'logging'))
import analyzer  # noqa: E402
import kestrel_log  # noqa: E402

failures = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


def policy(allow):
    return lambda url, body, timeout: {'result': {'allow': allow, 'reasons': [] if allow else ['denied by the sandbox action policy']}}


def make(allow=True):
    now, sent = [1_000_000.0], []
    log = kestrel_log.Logger('coding-agent', '1.0.0', 'test', sent.append, host='coding-agent-0')
    a = analyzer.Analyzer('http://opa', log, transport=policy(allow), guard=analyzer.registered_guard(clock=lambda: now[0]))
    return a, sent, now


S = {'id': 's-1', 'developer': 'dev1@kestrel.mil', 'delegation': ['dev1@kestrel.mil', 'coding-agent'], 'trace_id': kestrel_log.new_trace_id()}
RUN = {'kind': 'run', 'command': 'git status', 'step': 1}

a, sent, now = make()
expect('an action inside the limit is allowed', a.decide(RUN, S)['allow'])
now[0] += 31 * 60
expect('an action past 30 minutes is refused', not a.decide(RUN, S)['allow'])
expect('the timed-out session is logged as ended', any(r['action'] == 'session-end' and 'timed out' in r['termination_reason'] for r in sent))
try:
    a.resume(S, 'priya.raman', 'isso')
    expect('a timed-out session waits for its own developer', False)
except PermissionError:
    expect('a timed-out session waits for its own developer', True)
rec = a.resume(S, 'dev1@kestrel.mil', 'developer')
expect('the developer re-authorizes it, logged with the person', rec['action'] == 'session-resumed' and 'dev1@kestrel.mil' in rec['approval'])
expect('the resumed session gets a fresh window', a.decide(RUN, S)['allow'])

a, sent, now = make(allow=False)
for _ in range(3):
    a.decide(RUN, S)
expect('three denials suspend the session', any(r['action'] == 'session-suspended' for r in sent))
a.transport = policy(True)
expect('a suspended session is refused even where the policy allows', not a.decide(RUN, S)['allow'])
a.resume(S, 'priya.raman', 'isso')
expect('an ISSO resumes a suspended session', a.decide(RUN, S)['allow'])

a, sent, now = make()
expect('an action kind the registration does not hold is refused', not a.decide({'kind': 'browse', 'url': 'x', 'step': 1}, S)['allow'])
expect('and suspends the session at once', not a.decide(RUN, S)['allow'] and any(r['action'] == 'session-suspended' for r in sent))

if failures:
    sys.exit(f'{len(failures)} cases went wrong: {failures}')
print("the coding agent's analyzer ends, suspends, and resumes sessions as the agent register sets")
