"""Prove the enforcement point client fails closed. DA-1.2.3.

A local HTTP server stands in for the decision service and answers each case its own way.
Only an explicit allow may come back as an allow.
Run from the repository root: python infra/access/test_pep.py
"""
import http.server, json, os, socket, sys, threading, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pep import decide, flow

MODE = {'v': None}


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length', 0)))
        m = MODE['v']
        if m == 'slow':
            time.sleep(1)
        status, body = {
            'allow': (200, {'result': {'allow': True, 'obligations': ['flag-unverified-provenance']}}),
            'deny': (200, {'result': {'allow': False, 'reasons': ['NOFORN information goes to United States citizens only']}}),
            'no-result': (200, {}),
            'string-allow': (200, {'result': {'allow': 'true'}}),
            'error': (500, {'code': 'internal_error'}),
            'slow': (200, {'result': {'allow': True}}),
            'flow-review': (200, {'result': {'result': 'review'}}),
            'flow-odd': (200, {'result': {'result': 'maybe'}}),
            'garbage': (200, None),
        }[m]
        data = json.dumps(body).encode() if m != 'garbage' else b'not json'
        try:
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            pass  # The client gave up first, which is the timeout case.


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}'
s = socket.socket()
s.bind(('127.0.0.1', 0))
closed = f'http://127.0.0.1:{s.getsockname()[1]}'
s.close()

failed = []


def case(name, mode, want, base=url, fn=None):
    MODE['v'] = mode
    got = (fn or (lambda b: decide({'team': 'Mission Team 1'}, {}, 'read', base=b)['allow']))(base)
    print(f"{'ok' if got == want else 'WRONG'}: {name}")
    if got != want:
        failed.append(name)


case('an explicit allow is an allow', 'allow', True)
case('an explicit deny is a deny', 'deny', False)
case('an answer without a result is a deny', 'no-result', False)
case('an allow that is not the boolean true is a deny', 'string-allow', False)
case('an error status is a deny', 'error', False)
case('a body that is not JSON is a deny', 'garbage', False)
case('a timeout is a deny', 'slow', False)
case('a refused connection is a deny', 'allow', False, base=closed)
case('no configured service is a deny', 'allow', False, base='')
MODE['v'] = 'allow'
if decide({}, {}, 'read', base=url)['obligations'] != ['flag-unverified-provenance']:
    failed.append('an allow carries its obligations')
case('a flow review is a review', 'flow-review', 'review', fn=lambda b: flow({}, [], 'x', base=b))
case('an unknown flow result is a deny', 'flow-odd', 'deny', fn=lambda b: flow({}, [], 'x', base=b))
case('a flow with no service answering is a deny', 'flow-review', 'deny', base=closed, fn=lambda b: flow({}, [], 'x', base=b))
# promote.py stops a bundle whose service allows what the policy denies.
from promote import check
MODE['v'] = 'allow'
if not check(url):
    failed.append('a service that allows everything passes the promotion probes')
MODE['v'] = 'error'
if not check(url):
    failed.append('a service that errors passes the promotion probes')
srv.shutdown()
if failed:
    sys.exit(f'{len(failed)} cases did not fail closed: {failed}')
print('the enforcement point client fails closed in every case')
