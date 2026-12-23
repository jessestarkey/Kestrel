"""The tool executor inside each tool's container group. AI-8.7.3 and AI-8.7.4.

Each container group in the agent-tools subnet runs this executor in front of one tool
class. For every request it receives, the executor:
  1. refuses a request whose signature does not verify against the planning tool
     gateway's public key, which the image carries, so a call that did not pass the
     gateway, or that differs from the one it approved, never runs,
  2. refuses a request for another tool, one past its expiry, or one whose nonce it has
     already run,
  3. runs the tool as a fresh process in a new scratch directory, under the class's CPU,
     memory, file size, and time limits, and deletes the directory when the process ends,
     so nothing one call leaves behind reaches the next.
The tool process inherits the container group's managed identity, which reaches only its
own store. The container group has no public address, no file share, and only the
subnet's egress to the spoke's private endpoints.
"""
import base64, json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gateway import canonical  # noqa: E402

FIELDS = {'session', 'delegation', 'action', 'tool', 'parameters', 'nonce', 'expires'}


def verify(signed, verifier, tool, spent, now=None):
    """Why a signed request may not run here, or an empty list."""
    now = time.time() if now is None else now
    try:
        req, sig = signed['request'], base64.b64decode(signed['signature'], validate=True)
    except (KeyError, TypeError, ValueError):
        return ['the request carries no signature']
    if set(req) != FIELDS:
        return ['the request is not one the gateway binds']
    if not verifier(canonical(req), sig):
        return ['the signature does not match the request the gateway approved']
    out = []
    if req['tool'] != tool:
        out.append(f"the request is for {req['tool']}, not this executor's {tool}")
    if req['expires'] < now:
        out.append('the approval has expired')
    if req['nonce'] in spent:
        out.append('the request has already run')
    return out


def limits(spec):
    """The resource limits one call's process runs under, from its tool class."""
    mem = int(spec['memory_gb'] * 1024 ** 3)
    return {'cpu_seconds': max(1, int(spec['timeout_seconds'] * spec['cpu'])), 'address_space': mem,
            'file_size': spec['scratch_mb'] * 1024 ** 2, 'wall_seconds': spec['timeout_seconds']}


def run(signed, verifier, tool, spec, command, spent):
    """Run one verified request as a fresh process, and return its output or a refusal."""
    why = verify(signed, verifier, tool, spent)
    if why:
        return json.dumps({'refused': why}).encode()
    spent.add(signed['request']['nonce'])
    lim = limits(spec)
    scratch = tempfile.mkdtemp(prefix='call-')

    def contain():
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (lim['cpu_seconds'], lim['cpu_seconds']))
        resource.setrlimit(resource.RLIMIT_AS, (lim['address_space'], lim['address_space']))
        resource.setrlimit(resource.RLIMIT_FSIZE, (lim['file_size'], lim['file_size']))

    try:
        p = subprocess.run(command, input=json.dumps(signed['request']['parameters']).encode(), cwd=scratch,
                           capture_output=True, timeout=lim['wall_seconds'], env=dict({'HOME': scratch, 'TMPDIR': scratch}, **({'SYSTEMROOT': os.environ.get('SYSTEMROOT', '')} if os.name == 'nt' else {})),
                           preexec_fn=contain if os.name == 'posix' else None)
        return p.stdout if p.returncode == 0 else json.dumps({'refused': ['the tool failed']}).encode()
    except subprocess.TimeoutExpired:
        return json.dumps({'refused': ['the tool ran past its time limit']}).encode()
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
