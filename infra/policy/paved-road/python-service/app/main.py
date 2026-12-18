"""A KESTREL Python service, scaffolded from the paved road. AP-2.2.2.

The platform package wires in the program's defaults: authentication on every route,
input validation that refuses unknown fields and oversized bodies, verified TLS for
outbound calls, JSON logs with a correlation ID, and generic error responses. Add routes
below. Keep the defaults, and change one only through the paved road catalog.
"""
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict, Field

from app.platform import auth, logs

MAX_BODY_BYTES = 1_048_576

logs.configure()
app = FastAPI(dependencies=[Depends(auth.require_token)], docs_url=None, redoc_url=None, openapi_url=None, debug=False)
app.add_exception_handler(HTTPException, logs.on_http_error)
app.add_exception_handler(RequestValidationError, logs.on_validation_error)


@app.middleware('http')
async def defaults(request: Request, call_next):
    request.state.correlation_id = logs.correlation_id(request)
    if int(request.headers.get('content-length') or 0) > MAX_BODY_BYTES:
        return logs.answer(request, 413, 'body over the limit')
    try:
        response = await call_next(request)
    except Exception as exc:
        return await logs.on_any_error(request, exc)
    response.headers['X-Correlation-ID'] = request.state.correlation_id
    return response


class Strict(BaseModel):
    """Every request model extends this, so an unknown field is refused, not ignored."""
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, str_max_length=4096)


class Example(Strict):
    name: str = Field(min_length=1, max_length=128, pattern=r'^[A-Za-z0-9 ._-]+$')
    count: int = Field(ge=0, le=1000)


@app.get('/healthz')
def healthz():
    return {'status': 'ok'}


@app.post('/example')
def example(body: Example, claims=Depends(auth.require_token)):
    return {'name': body.name, 'count': body.count, 'caller': claims['sub']}
