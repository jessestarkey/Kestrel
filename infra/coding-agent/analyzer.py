"""KESTREL's security analyzer for the coding agent. AP-2.1.4, with DE-2.4.8's records and
ID-3.3.8's session limits.

The OpenHands service hands every action a session proposes to this analyzer before the
sandbox runs it. The analyzer asks the sandbox action policy
(infra/policy/coding-agent) for a decision and refuses the action unless the policy
allows it. A policy that cannot be reached, times out, or returns no decision counts as
a denial, so the agent fails closed. Each decision is written through the shared
logging library as an agent tool-call record: a blocked action when it is refused, and a
dispatched one with its result once the tool returns. The session's end is written too.

The service also passes a SessionGuard built from the agent register (registered_guard),
so a session ends at its limit, and is suspended at its registered count of denials or on
an action kind its registration does not hold, before the policy is asked. A held session
resumes only through resume(), on the person the register entitles for its state.

The framework adapter that registers this class as the kestrel-opa analyzer is a thin
wrapper in the coding agent's service repository. It maps the framework's action objects
to the dictionaries below and its risk rating to rate().

    analyzer = Analyzer('http://localhost:8181', Logger('coding-agent', release, 'prod', sink), guard=registered_guard())
    decision = analyzer.decide(action, session)
    if decision['allow']:
        result = run(action)
        analyzer.record_result(action, session, decision, result)
"""
import json, os, sys
import urllib.request

POLICY_PATH = '/v1/data/sandbox_actions/decision'
UNREACHABLE = 'the sandbox action policy could not be reached, so the action is refused'


def registered_guard(root=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), clock=None):
    """The coding agent's session guard, from infra/identity/agents.yaml. Imported here
    only, so the analyzer itself loads without the register."""
    import yaml
    sys.path.insert(0, os.path.join(root, 'infra', 'agent-tools'))
    from session_guard import SessionGuard
    reg = yaml.safe_load(open(os.path.join(root, 'infra', 'identity', 'agents.yaml'), encoding='utf-8'))
    agent = next(a for a in reg['agents'] if a['id'] == 'coding-agent')
    return SessionGuard(reg['sessions']['coding-agent'], agent['tools'], **({'clock': clock} if clock else {}))


def post_json(url, body, timeout):
    req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


class Analyzer:
    def __init__(self, opa_url, logger, transport=post_json, timeout=2, guard=None):
        self.url = opa_url.rstrip('/') + POLICY_PATH
        self.log, self.transport, self.timeout, self.guard = logger, transport, timeout, guard

    def held(self, action, session):
        """Why the session may not act, before the policy is asked, or None. ID-3.3.8."""
        if self.guard is None:
            return None
        from session_guard import SessionHeld
        try:
            change = self.guard.check(session['id'], action.get('kind', 'unknown'))
        except SessionHeld as e:
            return str(e)
        if change:
            self._state(session, *change)
            return change[1]
        return None

    def _state(self, session, state, reason):
        base = dict(agent_session=session['id'], delegation=session['delegation'], user=session['developer'],
                    src='coding-agent', trace_id=session['trace_id'])
        if state == 'timed-out':
            self.log.agent('session-end', 'denied', termination_reason=f'timed out: {reason}', **base)
        else:
            self.log.agent('session-suspended', 'denied', termination_reason=reason, **base)

    def resume(self, session, by, role):
        """Let a held session go on, on a person the register entitles. ID-3.3.8."""
        r = self.guard.resume(session['id'], by, role)
        return self.log.agent('session-resumed', 'success', approval=f"{by}:{role} re-authorized the {r['resumed_from']} session",
                              agent_session=session['id'], delegation=session['delegation'], user=session['developer'],
                              src='coding-agent', trace_id=session['trace_id'])

    def decide(self, action, session):
        """The policy's decision on one action, failing closed on any error."""
        reason = self.held(action, session)
        if reason:
            decision = {'allow': False, 'reasons': [reason]}
            self._record(action, session, decision, 'blocked', 'denied', None)
            return decision
        try:
            result = self.transport(self.url, {'input': {'action': action, 'session': session}}, self.timeout).get('result')
            if not isinstance(result, dict) or not isinstance(result.get('allow'), bool):
                raise ValueError('no decision')
            decision = {'allow': result['allow'], 'reasons': list(result.get('reasons') or [])}
        except Exception:
            decision = {'allow': False, 'reasons': [UNREACHABLE]}
        if not decision['allow']:
            self._record(action, session, decision, 'blocked', 'denied', None)
            if self.guard is not None:
                change = self.guard.denied(session['id'])
                if change:
                    self._state(session, *change)
        return decision

    @staticmethod
    def rate(decision):
        """The framework's risk rating for a decision. A refused action is HIGH."""
        return 'LOW' if decision['allow'] else 'HIGH'

    def record_result(self, action, session, decision, result):
        """Write the dispatched record once the tool returns, with its status only."""
        ok = str(result.get('status', '')).lower() in ('ok', 'success', '0')
        self._record(action, session, decision, 'dispatched', 'success' if ok else 'failure',
                     {k: result[k] for k in ('status', 'object') if k in result})

    def end_session(self, session, reason):
        return self.log.agent('session-end', 'success', agent_session=session['id'], delegation=session['delegation'],
                              termination_reason=reason, user=session['developer'], src='coding-agent', trace_id=session['trace_id'])

    def _record(self, action, session, decision, disposition, result, tool_result):
        params = {k: v for k, v in action.items() if k not in ('kind', 'step')}
        fields = dict(tool=action.get('kind', 'unknown'), parameters=params, plan_step=str(action.get('step', 'unknown')),
                      approval=session.get('approval', 'none'), delegation=session['delegation'],
                      policy_decision='allow' if decision['allow'] else 'deny',
                      policy_reason='; '.join(decision['reasons']) or 'allowed by the sandbox action policy',
                      disposition=disposition, agent_session=session['id'], user=session['developer'],
                      src='sandbox', trace_id=session['trace_id'])
        if tool_result is not None:
            fields['tool_result'] = tool_result
        return self.log.agent('tool-call', result, **fields)
