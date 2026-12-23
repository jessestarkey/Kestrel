"""The planning tool gateway. AI-8.7.1, AI-8.7.2, and AI-8.7.4, under AISP Section 2.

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
Every outcome is written as an agent tool-call record through the shared logging
library, so Splunk sees dispatched, blocked, and escalated calls alike.

The signer, the executor, the operator confirmation, and the policy transport are passed
in, so the service binds them to Key Vault, the tool container groups, the planning
console, and OPA, and the tests bind them to fakes.
"""
import base64, hashlib, json, os, re, secrets, time, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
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

    def __init__(self, sid, operator, delegation, trace_id, request_text):
        self.id, self.operator, self.delegation, self.trace_id = sid, operator, delegation, trace_id
        self.untrusted, self.instructions_seen = [], False
        self.known_ids = set(re.findall(r'[A-Z]+-[0-9]+', request_text))

    def observe(self, value, markers):
        """Record a tool response as untrusted content, with any identifiers it carries."""
        text = json.dumps(value) if not isinstance(value, str) else value
        self.untrusted.append(words(text))
        self.known_ids |= set(re.findall(r'[A-Z]+-[0-9]+', text))
        low = ' '.join(words(text))
        if any(' '.join(words(m)) in low for m in markers):
            self.instructions_seen = True


def trace(session, action, params, contracts):
    """The provenance the policy decides on: text parameters that repeat a run of
    untrusted words, identifiers the session has not seen, and the instruction flag."""
    run = contracts['provenance']['traced_run_words']
    spec = contracts['actions'].get(action, {}).get('params', {})
    traced, unseen = [], []
    grams = set()
    for w in session.untrusted:
        grams |= {tuple(w[i:i + run]) for i in range(len(w) - run + 1)}
    for name, value in params.items() if isinstance(params, dict) else []:
        kind = (spec.get(name) or {}).get('type')
        if kind == 'text':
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
    def __init__(self, opa_url, logger, signer, executor, confirm, contracts=None, transport=post_json, timeout=2, clock=time.time):
        self.url = opa_url.rstrip('/') + POLICY_PATH
        self.log, self.sign, self.execute, self.confirm = logger, signer, executor, confirm
        self.c = contracts or load_contracts()
        self.transport, self.timeout, self.clock = transport, timeout, clock
        self.spent = set()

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
        prov = trace(session, action, params, self.c)
        d = self.decide(task, directive, prov)
        approval = 'none'
        if not d['allow'] and d['escalate']:
            self._record(session, action, params, step, d, 'escalated', 'denied', approval)
            ok = self.confirm(session, action, params, d['reasons'], self.c['agents']['mission-planning-agent']['escalation_timeout_seconds'])
            if ok is not True:
                return self._block(session, action, params, step, d, 'the operator did not confirm the escalated call', default, 'declined')
            approval = f'{session.operator}:confirmed'
        elif not d['allow']:
            return self._block(session, action, params, step, d, None, default, approval)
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
