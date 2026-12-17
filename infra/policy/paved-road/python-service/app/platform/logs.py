"""Logging and error handling defaults. Paved road, AP-2.2.2, under ASP Section 3.

Each request gets a correlation ID, from a valid X-Correlation-ID header or a new one,
and every log line is one JSON object on standard output, which the cluster's collector
sends to Splunk. A user who meets an error sees only a generic message and the
correlation ID. The detail goes to the log under the same ID.
"""
import json
import logging
import re
import sys
import time
import uuid

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

ID = re.compile(r'^[A-Za-z0-9-]{8,64}$')
MESSAGES = {400: 'The request was not valid.', 401: 'Sign-in is required.', 403: 'The request is not allowed.',
            404: 'Not found.', 413: 'The request is too large.'}


class JsonLines(logging.Formatter):
    def format(self, record):
        line = {'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(record.created)), 'level': record.levelname,
                'logger': record.name, 'message': record.getMessage()}
        line.update(getattr(record, 'fields', {}))
        if record.exc_info:
            line['exception'] = self.formatException(record.exc_info)
        return json.dumps(line)


def configure():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonLines())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)


log = logging.getLogger('kestrel.service')


def correlation_id(request: Request):
    given = request.headers.get('x-correlation-id', '')
    return given if ID.match(given) else str(uuid.uuid4())


def answer(request: Request, status: int, detail: str):
    cid = request.state.correlation_id
    log.warning('request failed', extra={'fields': {'correlation_id': cid, 'status': status, 'path': request.url.path, 'detail': detail}})
    body = {'error': MESSAGES.get(status, 'Something went wrong.'), 'correlation_id': cid}
    return JSONResponse(status_code=status, content=body, headers={'X-Correlation-ID': cid})


async def on_http_error(request: Request, exc: HTTPException):
    return answer(request, exc.status_code, getattr(request.state, 'auth_error', str(exc.detail)))


async def on_validation_error(request: Request, exc: RequestValidationError):
    return answer(request, 400, json.dumps(exc.errors(), default=str))


async def on_any_error(request: Request, exc: Exception):
    cid = request.state.correlation_id
    log.error('unhandled error', exc_info=exc, extra={'fields': {'correlation_id': cid, 'path': request.url.path}})
    return JSONResponse(status_code=500, content={'error': 'Something went wrong.', 'correlation_id': cid},
                        headers={'X-Correlation-ID': cid})
