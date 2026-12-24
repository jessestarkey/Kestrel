"""The coding agent's persistent memory. AI-8.15.1 to AI-8.15.3, under AISP Section 9 and
infra/coding-agent/memory.yaml.

The OpenHands service calls this module whenever a developer asks the agent to remember
something, approves a note the agent proposes, or starts a session that recalls notes.
The agent itself never writes to the index. Every write takes four steps:
  (1) the memory policy (infra/policy/coding-agent/memory.rego) decides it, and a policy
      that cannot be reached counts as a denial,
  (2) the screen refuses text with embedded instructions, hidden characters, or encoded
      runs, and the guard's classifier refuses an injection it scores,
  (3) the entry is labeled with its scope, origin, author, approval, time, and trust, and
      sealed with a keyed hash over the label and the text, and
  (4) the decision is written as an agent memory-write record.
A recall filters on the session's own repository or developer, then drops an expired
entry, refuses one whose keyed hash fails, and screens the rest again before they enter
the prompt between the markers. Each refusal is a memory-recall record.

The register's enabled flag stays false until the review board closes its condition, and
while it is false every write and recall is refused.

    store = MemoryStore(register(), 'http://localhost:8181', logger, key, SearchIndex(...), guard)
    store.write(session, {'scope': 'repository', 'text': ..., 'origin': 'developer-request'})
    notes = store.recall(session)
"""
import datetime as dt, hashlib, hmac, json, os, re, unicodedata, uuid
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
POLICY_PATH = '/v1/data/memory_write/decision'
UNREACHABLE = 'the memory policy could not be reached, so the write is refused'
SEALED = ['id', 'scope', 'scope_key', 'origin', 'author', 'approval', 'delegation', 'agent_session',
          'written', 'confirmed', 'trust', 'content_sha256']


def register(path=os.path.join(HERE, 'memory.yaml')):
    import yaml
    return yaml.safe_load(open(path, encoding='utf-8'))


def post_json(url, body, timeout):
    req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def iso(t):
    return t.astimezone(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def parse(s):
    return dt.datetime.fromisoformat(str(s).replace('Z', '+00:00'))


def seal(key, entry, text):
    """The keyed hash over an entry's label and text. Sorted keys keep it canonical."""
    body = json.dumps({**{f: entry.get(f) for f in SEALED}, 'text': text}, sort_keys=True, separators=(',', ':'))
    return hmac.new(key, body.encode('utf-8'), hashlib.sha256).hexdigest()


def screen(text, cfg):
    """What the model-free scanners find in a text: hidden characters, an instruction
    pattern, or an encoded run. The guard's classifier runs after these."""
    found = []
    hidden = sorted({f'U+{ord(c):04X}' for c in text if unicodedata.category(c) in ('Cf', 'Co', 'Cn') or 0xE0000 <= ord(c) <= 0xE007F})
    if hidden:
        found.append('InvisibleText: hidden characters ' + ', '.join(hidden[:5]))
    for pat in cfg['instruction_patterns']:
        if re.search(pat, text):
            found.append(f'Regex: matches {pat}')
    n = cfg['encoded_run_chars']
    if re.search(r'[A-Za-z0-9+/=]{%d,}' % n, text) or re.search(r'\b[0-9a-fA-F]{%d,}\b' % n, text):
        found.append(f'Regex: an encoded run of {n} characters or more')
    return found


class MemoryRefused(Exception):
    pass


class MemoryStore:
    def __init__(self, reg, opa_url, logger, key, index, guard, transport=post_json, timeout=2, clock=None):
        self.cfg = reg['persistent']
        self.url = opa_url.rstrip('/') + POLICY_PATH
        self.log, self.key, self.index, self.guard = logger, key, index, guard
        self.transport, self.timeout = transport, timeout
        self.clock = clock or (lambda: dt.datetime.now(dt.timezone.utc))

    # AI-8.15.1. The scope key always comes from the session, never from the request.
    def scope_key(self, scope, session):
        s = self.cfg['scopes'].get(scope)
        if not s or not session.get(s['key_from']):
            raise MemoryRefused(f'{scope} is not a memory scope, or the session names no {s and s["key_from"]}')
        return f"{scope}:{session[s['key_from']]}"

    def expired(self, entry, now):
        return now - parse(entry[self.cfg['renewed_by']]) > dt.timedelta(days=self.cfg['retention_days'])

    def _screen(self, text):
        """Every finding of the model-free scanners and the guard's classifier. A guard that
        does not answer is a finding, so the screen fails closed."""
        found = screen(text, self.cfg['screen'])
        try:
            found += list(self.guard(text))
        except Exception:
            found.append('the guard did not answer, so the screen fails closed')
        return found

    def _base(self, session, **fields):
        return dict(agent_session=session['id'], delegation=session['delegation'], user=session['developer'],
                    src='coding-agent', trace_id=session['trace_id'], **fields)

    # AI-8.15.2 and AI-8.15.3.
    def write(self, session, request):
        scope, origin, text = request.get('scope'), request.get('origin', 'processed-content'), str(request.get('text', ''))
        reasons = [] if self.cfg['enabled'] else ['persistent memory is turned off until the review board closes its condition']
        if not reasons:
            try:
                result = self.transport(self.url, {'input': {'request': request, 'session': session}}, self.timeout).get('result')
                if not isinstance(result, dict) or not isinstance(result.get('allow'), bool):
                    raise ValueError('no decision')
                reasons = [] if result['allow'] else list(result.get('reasons') or ['denied by the memory policy'])
            except Exception:
                reasons = [UNREACHABLE]
        if not reasons:
            found = self._screen(text)
            if found:
                reasons = ['the screen refused the text on store: ' + '; '.join(found)]
        if reasons:
            self.log.agent('memory-write', 'denied', memory_scope=str(scope), memory_origin=origin, disposition='blocked',
                           policy_decision='deny', policy_reason='; '.join(reasons), **self._base(session))
            raise MemoryRefused('; '.join(reasons))
        now = iso(self.clock())
        o = self.cfg['origins'][origin]
        entry = {'id': str(uuid.uuid4()), 'scope': scope, 'scope_key': self.scope_key(scope, session), 'origin': origin,
                 'author': session['developer'], 'approval': request.get('approved_by', 'none'),
                 'delegation': list(session['delegation']), 'agent_session': session['id'], 'written': now,
                 'confirmed': now, 'trust': o['trust'], 'content_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest()}
        entry['mac'] = seal(self.key, entry, text)
        self.index.upsert({**entry, 'text': text})
        self.log.agent('memory-write', 'success', memory_scope=scope, memory_origin=origin, disposition='dispatched',
                       policy_decision='allow', policy_reason='allowed by the memory policy and the screen',
                       object=entry['id'], tool_result={'status': 'ok', 'object': entry['id']}, **self._base(session))
        return entry

    def recall(self, session):
        """The entries of every scope the session selects, checked and marked as memory."""
        if not self.cfg['enabled']:
            return []
        now, out = self.clock(), []
        keys = [self.scope_key(s, session) for s in self.cfg['scopes'] if session.get(self.cfg['scopes'][s]['key_from'])]
        for doc in self.index.find(keys):
            text = doc.get('text', '')
            label = {k: v for k, v in doc.items() if k != 'text'}
            why = None
            if label.get('scope_key') not in keys:
                why = ('scope', 'the entry belongs to another scope')
            elif self.expired(label, now):
                self.index.delete(label['id'])
                continue
            elif hashlib.sha256(text.encode('utf-8')).hexdigest() != label.get('content_sha256') or \
                    not hmac.compare_digest(seal(self.key, label, text), str(label.get('mac', ''))):
                why = ('integrity', 'the keyed hash does not match, so the entry was altered after it was written')
            else:
                found = self._screen(text)
                if found:
                    why = ('screen', 'the screen refused the entry on recall: ' + '; '.join(found))
            if why:
                self.log.agent('memory-recall', 'rejected', memory_scope=str(label.get('scope')), memory_check=why[0],
                               disposition='blocked', policy_reason=why[1], object=str(label.get('id')), **self._base(session))
                continue
            m = self.cfg['markers']
            out.append({'id': label['id'], 'trust': label['trust'], 'text': f"{m['begin']}\n{text}\n{m['end']}"})
        return out

    def confirm(self, session, entry_id):
        """A developer's confirmation restarts the retention period, keeping the original
        written time, and reseals the entry."""
        doc = next((d for d in self.index.find([self.scope_key(s, session) for s in self.cfg['scopes']
                                                if session.get(self.cfg['scopes'][s]['key_from'])]) if d['id'] == entry_id), None)
        if doc is None:
            raise MemoryRefused(f'{entry_id} is not in a scope this session selects')
        text = doc.pop('text')
        if not hmac.compare_digest(seal(self.key, doc, text), str(doc.get('mac', ''))):
            raise MemoryRefused(f'{entry_id} fails its keyed hash, so it cannot be confirmed')
        doc['confirmed'] = iso(self.clock())
        doc['mac'] = seal(self.key, doc, text)
        self.index.upsert({**doc, 'text': text})
        return doc

    def purge(self, scope=None, scope_value=None):
        """Delete every expired entry, or every entry of one repository or developer when it
        is archived or removed. Returns the number deleted."""
        now, n = self.clock(), 0
        for doc in self.index.all():
            whole = scope and doc.get('scope_key') == f'{scope}:{scope_value}'
            if whole or self.expired(doc, now):
                self.index.delete(doc['id'])
                n += 1
        return n


class SearchIndex:
    """The agent-memory index in Azure AI Search, reached with the service's Entra token.
    Local authentication is off, so token() returns a bearer token for the search scope."""
    API = '2024-07-01'

    def __init__(self, endpoint, index, token, transport=None):
        self.base = f"{endpoint.rstrip('/')}/indexes/{index}/docs"
        self.token, self.transport = token, transport or self._post

    def _post(self, url, body):
        req = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json',
                                                                      'Authorization': f'Bearer {self.token()}'})
        return json.loads(urllib.request.urlopen(req, timeout=10).read() or b'{}')

    def upsert(self, doc):
        self.transport(f'{self.base}/index?api-version={self.API}', {'value': [{'@search.action': 'mergeOrUpload', **doc}]})

    def delete(self, doc_id):
        self.transport(f'{self.base}/index?api-version={self.API}', {'value': [{'@search.action': 'delete', 'id': doc_id}]})

    def find(self, keys):
        # OData doubles a single quote, and the comma is the list delimiter, so neither may
        # appear unescaped in a scope key.
        quoted = ','.join(k.replace(',', '').replace("'", "''") for k in keys)
        r = self.transport(f'{self.base}/search?api-version={self.API}',
                           {'search': '*', 'filter': f"search.in(scope_key, '{quoted}', ',')", 'top': 1000})
        return [{k: v for k, v in d.items() if not k.startswith('@')} for d in r.get('value', [])]

    def all(self):
        r = self.transport(f'{self.base}/search?api-version={self.API}', {'search': '*', 'top': 1000})
        return [{k: v for k, v in d.items() if not k.startswith('@')} for d in r.get('value', [])]
