"""KESTREL's shared application logging library. DE-2.4.1, DE-2.4.3, DE-2.4.4, DE-2.4.5, DE-2.4.7, DE-2.4.8.

Published to Artifactory as kestrel-log, with schema.yaml packaged beside it. Every
first-party application writes its security events through a Logger, which builds each
record to the schema, drops forbidden fields, and sends it to Splunk's HTTP Event
Collector as the kestrel:app sourcetype.

A record that does not conform is never sent as it is. In dev and test the Logger raises
SchemaError, so the defect fails the team's tests. In stage and prod it sends a
schema-violation security event in its place, so the event is not lost and the gap shows
in Splunk.

    log = Logger('analyst-portal', release='1.4.0', env='prod', sink=HecSink(url, token_file))
    log.web('access-decision', 'success', user=upn, src=addr, trace_id=tid, route='GET /reports/{id}', object=rid)
    log.security('authorization-denial', user=upn, src=addr, trace_id=tid, reason='role analyst lacks release')
    log.workflow('approved', workflow='product-release', step='review', object=rid, initiator=author, user=upn, src=addr, trace_id=tid)

    @log.invocation(trigger='queue', identity=client_id)
    def handle(message, *, src, trace_id): ...

    log.agent('tool-call', 'denied', tool='git', parameters={'command': 'git push --force'}, plan_step='3',
              approval='none', delegation=[upn, 'coding-agent'], policy_decision='deny', policy_reason='force push',
              disposition='blocked', agent_session=sid, user=upn, src='sandbox', trace_id=tid)
"""
import datetime as dt
import functools
import json
import os
import re
import secrets
import socket
import ssl
import time
import urllib.request

import yaml

SCHEMA = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.yaml'), encoding='utf-8'))
TRACE = re.compile(r'[0-9a-f]{32}')


class SchemaError(ValueError):
    pass


def new_trace_id():
    """A W3C trace context trace ID, for a task that arrived with none."""
    return secrets.token_hex(16)


def now():
    t = dt.datetime.now(dt.timezone.utc)
    return t.strftime('%Y-%m-%dT%H:%M:%S.') + f'{t.microsecond // 1000:03d}+0000'


def redact(value, dropped, path=''):
    """Drop every forbidden key at any depth, and note where each was."""
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if str(k).lower() in SCHEMA['forbidden']:
                dropped.append(f'{path}{k}')
            else:
                out[k] = redact(v, dropped, f'{path}{k}.')
        return out
    if isinstance(value, list):
        return [redact(v, dropped, path) for v in value]
    return value


def problems(record):
    """What makes a record fail the schema, or an empty list."""
    out = [f'missing {f}' for f in SCHEMA['required'] if record.get(f) in (None, '')]
    cls = SCHEMA['classes'].get(record.get('class'))
    if cls is None:
        out.append(f'unknown class {record.get("class")}')
    else:
        if record.get('action') not in cls['actions']:
            out.append(f'action {record.get("action")} is not in class {record.get("class")}')
        out += [f'class {record["class"]} needs {f}' for f in SCHEMA['class_fields'][record['class']] if record.get(f) in (None, '')]
        extra = (SCHEMA.get('action_fields') or {}).get(record['class'], {}).get(record.get('action'), [])
        out += [f'{record["class"]}/{record.get("action")} needs {f}' for f in extra if record.get(f) in (None, '', [])]
        if 'disposition' in extra and record.get('disposition') not in SCHEMA['dispositions']:
            out.append(f'unknown disposition {record.get("disposition")}')
        if record.get('disposition') == 'dispatched' and record.get('tool_result') in (None, ''):
            out.append('a dispatched tool call needs tool_result')
    if record.get('result') not in SCHEMA['results']:
        out.append(f'unknown result {record.get("result")}')
    if record.get('env') not in SCHEMA['envs']:
        out.append(f'unknown env {record.get("env")}')
    if record.get('trace_id') and not TRACE.fullmatch(str(record['trace_id'])):
        out.append('trace_id is not 32 lowercase hex digits')
    known = set(SCHEMA['required']) | set(SCHEMA['optional'])
    out += [f'unknown field {k}' for k in record if k not in known]
    return out


class HecSink:
    """Splunk's HTTP Event Collector on the heavy forwarders, over TLS to the program root."""

    def __init__(self, url, token_file, cafile=None):
        self.url, self.token_file, self.cafile = url.rstrip('/'), token_file, cafile

    def __call__(self, record):
        token = open(self.token_file, encoding='utf-8').read().strip()
        body = json.dumps({'time': time.time(), 'host': record['host'], 'source': record['app'],
                           'sourcetype': SCHEMA['sourcetype'], 'index': SCHEMA['index'], 'event': record}).encode()
        req = urllib.request.Request(f'{self.url}/services/collector/event', body,
                                     {'Authorization': f'Splunk {token}', 'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=5, context=ssl.create_default_context(cafile=self.cafile)).read()


class Logger:
    def __init__(self, app, release, env, sink, host=None):
        if env not in SCHEMA['envs']:
            raise SchemaError(f'unknown env {env}')
        self.base = {'app': app, 'release': release, 'env': env, 'host': host or socket.gethostname()}
        self.sink = sink

    def emit(self, cls, action, result, **fields):
        dropped = []
        record = redact({**self.base, 'time': now(), 'class': cls, 'action': action, 'result': result, **fields}, dropped)
        if dropped:
            record['redacted'] = dropped
        wrong = problems(record)
        if wrong:
            if self.base['env'] in ('dev', 'test'):
                raise SchemaError('; '.join(wrong))
            record = {**self.base, 'time': record['time'], 'class': 'security', 'action': 'schema-violation',
                      'result': 'error', 'user': str(record.get('user') or 'anonymous'), 'src': str(record.get('src') or 'unknown'),
                      'trace_id': record['trace_id'] if TRACE.fullmatch(str(record.get('trace_id', ''))) else new_trace_id(),
                      'reason': f'{cls}/{action}: ' + '; '.join(wrong)}
        self.sink(record)
        return record

    # DE-2.4.1: request, session, authentication, authorization, and state-changing events.
    def web(self, action, result, **fields):
        return self.emit('web', action, result, **fields)

    # DE-2.4.7: explicit security events, kept apart from the request log.
    def security(self, action, result='denied', **fields):
        return self.emit('security', action, result, **fields)

    # DE-2.4.4: each step of a business transaction, with the principal behind it.
    def workflow(self, step_action, result='success', **fields):
        return self.emit('workflow', step_action, result, **fields)

    # DE-2.4.8: one record per agent tool call or action, dispatched, blocked, or escalated,
    # and one when the session ends.
    def agent(self, action, result, **fields):
        return self.emit('agent', action, result, **fields)

    # DE-2.4.3: one record per function invocation, with its trigger, identity, and duration.
    def invocation(self, trigger, identity):
        def wrap(fn):
            @functools.wraps(fn)
            def run(*args, src, trace_id=None, user='anonymous', **kwargs):
                started, result = time.monotonic(), 'error'
                try:
                    value = fn(*args, src=src, trace_id=trace_id, **kwargs)
                    result = 'success'
                    return value
                finally:
                    self.emit('invocation', 'function-invocation', result, user=user, src=src,
                              trace_id=trace_id or new_trace_id(), trigger=trigger, identity=identity,
                              object=fn.__name__, duration_ms=int((time.monotonic() - started) * 1000))
            return run
        return wrap
