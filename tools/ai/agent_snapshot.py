"""Preserve an agent session's record before the agent is suspended or terminated.
AI-8.14.3, under AISP Section 7 and tools/ai/kill-switch.yaml.

The input is the session's records exported from Splunk as JSON lines (index=app
sourcetype="kestrel:app" class=agent agent_session=<id>). The manifest names the session,
the agent, the delegation, every tool call with its policy decision and disposition, the
first and last record times, and the SHA-256 of the export, so the export kept with the
incident record can be shown unchanged. It refuses an export with no records for the
session, or with records from another session mixed in.

Run from the repository root:
    python tools/ai/agent_snapshot.py EXPORT SESSION --out FILE
"""
import argparse, hashlib, json, sys


def manifest(path, session):
    raw = open(path, 'rb').read()
    rows = [json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
    if not rows:
        raise ValueError('the export holds no records')
    other = sorted({r.get('agent_session') for r in rows} - {session}, key=str)
    if other:
        raise ValueError(f'the export mixes in other sessions: {other}')
    calls = [r for r in rows if r.get('action') == 'tool-call']
    ended = [r for r in rows if r.get('action') == 'session-end']
    return {
        'session': session,
        'agent': rows[0].get('app'),
        'delegation': rows[0].get('delegation'),
        'records': len(rows),
        'first': min(r.get('time', '') for r in rows),
        'last': max(r.get('time', '') for r in rows),
        'tool_calls': [{k: r.get(k) for k in ('time', 'tool', 'plan_step', 'policy_decision', 'disposition')} for r in calls],
        'denied': sum(1 for r in calls if r.get('policy_decision') == 'deny'),
        'ended': ended[-1].get('termination_reason') if ended else None,
        'sha256': hashlib.sha256(raw).hexdigest(),
    }


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('export')
    ap.add_argument('session')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    try:
        m = manifest(a.export, a.session)
    except (OSError, ValueError) as e:
        print(e)
        return 1
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(m, f, indent=2)
    print(f"{m['records']} records of session {a.session} preserved, {m['denied']} denied calls, export {m['sha256'][:16]}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
