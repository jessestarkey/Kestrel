"""The planning tool gateway. AI-8.7.1, AI-8.7.2, AI-8.7.4, ID-3.3.5, ID-3.3.6, and
ID-3.3.8, under AISP Section 2 and AMP Sections 4 and 7.

The mission-planning agent's function invocation filter hands every tool call to
ToolGateway.handle(), and the agent has no other route to a tool. For each directive the
gateway:
  1. traces the directive's parameters against the untrusted content the session holds,
  2. asks the tool-call policy (infra/policy/agent-tools) for a decision, and treats an
     unreachable policy or a missing decision as a denial,
  3. returns the action's safe default on a denial, and logs and alerts the block,
  4. holds an escalated directive until the operator confirms it, and refuses it if the
     operator declines or the hold times out,
  5. signs the approved request with a fresh nonce and a short expiry, and hands it to
     the tool's executor, which runs only a request that verifies (executor.py),
  6. checks the tool's response against the action's response schema and size before it
     re-enters the model's context, and returns the safe default if it fails.
Before any of that, the gateway holds the call when the planning tools' catalog no longer
matches its approval (catalog.py), when the session's delegation chain does not run from
its operator to the agent within the registered depth, when the directive is for another
task than the session's signed task record names, or when the session guard has ended or
suspended the session (session_guard.py). A draft of a kind the contracts' route_check
names must also pass the deterministic route check (route_check.py) before the policy is
asked, and no operator confirmation overrides a failed route. Every outcome is written as an agent tool-call record through the shared logging
library, so Splunk sees dispatched, blocked, and escalated calls alike.

The signer, the executor, the operator confirmation, and the policy transport are passed
in, so the service binds them to Key Vault, the tool container groups, the planning
console, and OPA, and the tests bind them to fakes.
"""
import base64, datetime as dt, hashlib, json, os, re, secrets, sys, time, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import catalog  # noqa: E402
import route_check  # noqa: E402
from session_guard import SessionGuard, SessionHeld  # noqa: E402

AGENT = 'planning-agent'
PROVIDER = 'planning-tools'
POLICY_PATH = '/v1/data/agent_tool_calls/decision'
UNREACHABLE = 'the tool-call policy could not be reached, so the call is refused'


def load_contracts(path=os.path.join(HERE, 'contracts.yaml')):
    return yaml.safe_load(open(path, encoding='utf-8'))


def post_json(url, body, timeout):
    req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def words(text):
    return re.findall(r"[a-z0-9']+", str(text).lower())


class Session:
    """What one operator session has seen: untrusted text, and identifiers that arrived
    in the operator's request or in a validated tool response."""

    def __init__(self, sid, operator, delegation, trace_id, request_text, task=None):
        self.id, self.operator, self.delegation, self.trace_id = sid, operator, delegation, trace_id
        # The task the planning console's signed task record names, once it is verified.
        self.task = task
        self.untrusted, self.instructions_seen = [], False
        # Each approved area a validated get_approved_areas response returned, as its kind
        # and polygon text, which the route check reads.
        self.areas = {}
        self.known_ids = set(re.findall(r'[A-Z]+-[0-9]+', request_text))

    def observe(self, value, markers):
        """Record a tool response as untrusted content, with any identifiers it carries."""
        text = json.dumps(value) if not isinstance(value, str) else value
        self.untrusted.append(words(text))
        self.known_ids |= set(re.findall(r'[A-Z]+-[0-9]+', text))
        low = ' '.join(words(text))
        if any(' '.join(words(m)) in low for m in markers):
            self.instructions_seen = True

    def record_areas(self, value):
        for a in value.get('areas') or []:
            self.areas[a['area_id']] = (a['kind'], a['polygon'])


def trace(session, action, params, contracts):
    """The provenance the policy decides on: text parameters that repeat a run of
    untrusted words, identifiers the session has not seen, and the instruction flag."""
    run = contracts['provenance']['traced_run_words']
    spec = contracts['actions'].get(action, {}).get('params', {})
    traced, unseen = [], []
    grams = set()
    for w in session.untrusted:
        grams |= {tuple(w[i:i + run]) for i in range(len(w) - run + 1)}
    # The route admits only coordinates, and the route check refuses anything else before
    # tracing runs, so a route that follows an area's boundary is not read as repeated text.
    route = (contracts.get('route_check') or {}).get('param') if action == 'submit_draft' else None
    for name, value in params.items() if isinstance(params, dict) else []:
        kind = (spec.get(name) or {}).get('type')
        if kind == 'text' and name != route:
            w = words(value)
            if any(tuple(w[i:i + run]) in grams for i in range(len(w) - run + 1)):
                traced.append(name)
        elif kind in ('id', 'id-list'):
            for v in value if isinstance(value, list) else [value]:
                if isinstance(v, str) and v not in session.known_ids:
                    unseen.append(v)
    return {'traced_params': sorted(traced), 'unseen_ids': sorted(set(unseen)), 'instructions_seen': session.instructions_seen}


def conforms(spec, value):
    """Whether a value matches a closed response schema in the contracts' terms."""
    if not isinstance(value, dict) or set(value) - set(spec) or set(spec) - set(value):
        return False
    return all(field_ok(s, value[k]) for k, s in spec.items())


def field_ok(s, v):
    t = s['type']
    if t == 'text':
        return isinstance(v, str) and len(v) <= s['max_length']
    if t == 'id':
        return isinstance(v, str) and (v == '' or re.fullmatch(s['pattern'][1:-1], v) is not None)
    if t == 'integer':
        return isinstance(v, int) and not isinstance(v, bool) and s['min'] <= v <= s['max']
    if t == 'enum':
        return v in s['values']
    if t == 'list':
        return isinstance(v, list) and len(v) <= s['max_items'] and all(conforms(s['items'], x) for x in v)
    return False


def canonical(request):
    return json.dumps(request, sort_keys=True, separators=(',', ':')).encode()


class ToolGateway:
    def __init__(self, opa_url, logger, signer, executor, confirm, contracts=None, transport=post_json, timeout=2, clock=time.time,
                 registration=None):
        self.url = opa_url.rstrip('/') + POLICY_PATH
        self.log, self.sign, self.execute, self.confirm = logger, signer, executor, confirm
        self.c = contracts or load_contracts()
        self.transport, self.timeout, self.clock = transport, timeout, clock
        self.spent = set()
        # ID-3.3.5. The catalog is compared each time the gateway connects, so a changed or
        # expired provider holds every call until it is re-reviewed.
        self.reg = registration or catalog.load()
        agent = next(a for a in self.reg['agents'] if a['id'] == AGENT)
        self.agent_name = agent['identity']['delegation_name']
        self.max_depth = self.reg['delegation']['max_depth']
        self.provider_problems = catalog.verify(self.reg, PROVIDER, dt.date.fromtimestamp(clock()))
        self.guard = SessionGuard(self.reg['sessions'][AGENT], agent['tools'], clock)

    def hold(self, session, task, action):
        """Why the call may not proceed before any policy is asked, or None. ID-3.3.5,
        ID-3.3.6, and ID-3.3.8."""
        problems = list(self.provider_problems)
        chain = list(session.delegation or [])
        if len(chain) > self.max_depth or chain[:1] != [session.operator] or chain[-1:] != [self.agent_name]:
            problems.append(f'the delegation {chain} does not run from the operator to {self.agent_name} within {self.max_depth} hops')
        if session.task is not None and task != session.task:
            problems.append(f'the session\'s task record names {session.task}, not {task}')
        if problems:
            return '; '.join(problems)
        try:
            change = self.guard.check(session.id, action)
        except SessionHeld as e:
            return str(e)
        if change:
            self._held(session, *change)
            return change[1]
        return None

    def _held(self, session, state, reason):
        """Write the session's end or suspension. A suspension alerts the ISSO in Splunk."""
        base = dict(agent_session=session.id, delegation=session.delegation, user=session.operator,
                    src='planning-tool-gateway', trace_id=session.trace_id)
        if state == 'timed-out':
            self.log.agent('session-end', 'denied', termination_reason=f'timed out: {reason}', **base)
        else:
            self.log.agent('session-suspended', 'denied', termination_reason=reason, **base)

    def _denied(self, session):
        change = self.guard.denied(session.id)
        if change:
            self._held(session, *change)

    def resume(self, session, by, role):
        """Let a held session go on, on a person the register entitles. ID-3.3.8."""
        r = self.guard.resume(session.id, by, role)
        return self.log.agent('session-resumed', 'success', approval=f"{by}:{role} re-authorized the {r['resumed_from']} session",
                              agent_session=session.id, delegation=session.delegation, user=session.operator,
                              src='planning-tool-gateway', trace_id=session.trace_id)

    def decide(self, task, directive, prov):
        try:
            r = self.transport(self.url, {'input': {'task': task, 'directive': directive, 'provenance': prov}}, self.timeout).get('result')
            if not isinstance(r, dict) or not isinstance(r.get('allow'), bool):
                raise ValueError('no decision')
            return {'allow': r['allow'], 'escalate': bool(r.get('escalate')), 'reasons': list(r.get('reasons') or [])}
        except Exception:
            return {'allow': False, 'escalate': False, 'reasons': [UNREACHABLE]}

    def handle(self, session, task, directive, step):
        action = directive.get('action', 'unknown')
        params = directive.get('parameters', {})
        contract = self.c['actions'].get(action)
        default = contract['safe_default'] if contract else {}
        held = self.hold(session, task, action)
        if held:
            return self._block(session, action, params, step, {'allow': False, 'escalate': False, 'reasons': []}, held, default, 'none')
        rules = self.c.get('route_check') or {}
        if action == 'submit_draft' and isinstance(params, dict) and (params.get('kind') in rules.get('applies_to', []) or rules.get('param') in params):
            bad = route_check.check(params, session.areas, rules)
            if bad:
                out = self._block(session, action, params, step, {'allow': False, 'escalate': False, 'reasons': bad}, None, default, 'none')
                self._denied(session)
                return out
        prov = trace(session, action, params, self.c)
        d = self.decide(task, directive, prov)
        approval = 'none'
        if not d['allow'] and d['escalate']:
            self._record(session, action, params, step, d, 'escalated', 'denied', approval)
            ok = self.confirm(session, action, params, d['reasons'], self.c['agents']['mission-planning-agent']['escalation_timeout_seconds'])
            if ok is not True:
                out = self._block(session, action, params, step, d, 'the operator did not confirm the escalated call', default, 'declined')
                self._denied(session)
                return out
            approval = f'{session.operator}:confirmed'
        elif not d['allow']:
            out = self._block(session, action, params, step, d, None, default, approval)
            self._denied(session)
            return out
        request = {'session': session.id, 'delegation': session.delegation, 'action': action,
                   'tool': contract['tool'], 'parameters': params,
                   'nonce': secrets.token_hex(self.c['integrity']['nonce_bytes']),
                   'expires': int(self.clock()) + self.c['integrity']['valid_seconds']}
        signed = {'request': request, 'signature': base64.b64encode(self.sign(canonical(request))).decode()}
        self.spent.add(request['nonce'])
        raw = self.execute(contract['tool'], signed)
        limit = self.c['tools'][contract['tool']]['max_response_bytes']
        try:
            if len(raw) > limit:
                raise ValueError(f'the response is larger than {limit} bytes')
            value = json.loads(raw)
            if not conforms(contract['response'], value):
                raise ValueError('the response does not match its schema')
        except ValueError as e:
            d = dict(d, allow=False, reasons=[str(e)])
            return self._block(session, action, params, step, d, None, default, approval)
        session.observe(value, self.c['provenance']['instruction_markers'])
        if action == 'get_approved_areas':
            session.record_areas(value)
        self._record(session, action, params, step, d, 'dispatched', 'success', approval,
                     {'status': 'ok', 'object': value.get('report_id') or value.get('request_id') or value.get('draft_id') or action})
        return value

    def _block(self, session, action, params, step, d, reason, default, approval):
        d = dict(d, allow=False, reasons=d['reasons'] + ([reason] if reason else []))
        self._record(session, action, params, step, d, 'blocked', 'denied', approval)
        return default

    def summarize(self, action, params):
        """The parameters as logged: identifiers and numbers as they are, and free text as
        its length and digest, so a draft's content never reaches the log index."""
        if not isinstance(params, dict):
            return {'unparsed': hashlib.sha256(str(params).encode()).hexdigest()}
        spec = self.c['actions'].get(action, {}).get('params', {})
        out = {}
        for k, v in params.items():
            if (spec.get(k) or {}).get('type') in ('id', 'id-list', 'integer', 'enum'):
                out[k] = v
            else:
                out[k] = {'chars': len(str(v)), 'sha256': hashlib.sha256(str(v).encode()).hexdigest()}
        return out

    def _record(self, session, action, params, step, d, disposition, result, approval, tool_result=None):
        fields = dict(tool=action, parameters=self.summarize(action, params),
                      plan_step=str(step), approval=approval, delegation=session.delegation,
                      policy_decision='allow' if d['allow'] else 'deny',
                      policy_reason='; '.join(d['reasons']) or 'allowed by the tool-call policy',
                      disposition=disposition, agent_session=session.id, user=session.operator,
                      src='planning-tool-gateway', trace_id=session.trace_id)
        if tool_result is not None:
            fields['tool_result'] = tool_result
        return self.log.agent('tool-call', result, **fields)
