"""Prove probe.py tells a current certificate from a stale or wrong one. DA-3.8.2 and DA-3.9.1.

It makes a test root and three leaf certificates with openssl, serves each from a local
TLS server, and probes it with a 30-day renewal window:
  - a 120-day certificate for localhost must pass;
  - a 10-day certificate, as if a renewal was never picked up, must fail;
  - a certificate for another name must fail verification;
  - the 120-day certificate must fail when another issuer is expected.

Run from the repository root: python tools/certs/test_probe.py
"""
import os, shutil, socket, ssl, subprocess, sys, tempfile, threading

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = os.path.join(HERE, 'probe.py')


def openssl(*args, cwd):
    subprocess.run(['openssl', *args], cwd=cwd, check=True, capture_output=True)


def make(tmp):
    openssl('req', '-x509', '-newkey', 'rsa:3072', '-nodes', '-keyout', 'ca.key', '-out', 'ca.pem',
            '-days', '30', '-subj', '/CN=Test Root', '-addext', 'basicConstraints=critical,CA:TRUE',
            '-addext', 'keyUsage=critical,keyCertSign,cRLSign', cwd=tmp)
    for name, days, host in [('fresh', 120, 'localhost'), ('stale', 10, 'localhost'), ('wrong', 120, 'other.example')]:
        openssl('req', '-newkey', 'rsa:3072', '-nodes', '-keyout', f'{name}.key', '-out', f'{name}.csr',
                '-subj', f'/CN={host}', cwd=tmp)
        with open(os.path.join(tmp, f'{name}.ext'), 'w') as f:
            f.write(f'subjectAltName=DNS:{host}\nextendedKeyUsage=serverAuth\n')
        openssl('x509', '-req', '-in', f'{name}.csr', '-CA', 'ca.pem', '-CAkey', 'ca.key', '-CAcreateserial',
                '-days', str(days), '-extfile', f'{name}.ext', '-out', f'{name}.pem', cwd=tmp)


def serve(tmp, name):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(os.path.join(tmp, f'{name}.pem'), os.path.join(tmp, f'{name}.key'))
    srv = socket.socket()
    srv.bind(('127.0.0.1', 0))
    srv.listen(1)

    def accept():
        conn, _ = srv.accept()
        try:
            with ctx.wrap_socket(conn, server_side=True):
                pass
        except (ssl.SSLError, OSError):
            pass
        srv.close()
    threading.Thread(target=accept, daemon=True).start()
    return srv.getsockname()[1]


tmp = tempfile.mkdtemp()
try:
    make(tmp)
    failed = []
    for name, issuer, should_pass, expect in [('fresh', 'Test Root', True, 'outside their renewal window'),
                                              ('stale', 'Test Root', False, 'inside its 30-day renewal window'),
                                              ('wrong', 'Test Root', False, 'fails verification'),
                                              ('fresh', 'KESTREL-ISSUING-CA-1', False, 'not by KESTREL-ISSUING-CA-1')]:
        port = serve(tmp, name)
        r = subprocess.run([sys.executable, PROBE, '--ca', os.path.join(tmp, 'ca.pem'), '--target', f'localhost:{port}:30', '--issuer', issuer],
                           capture_output=True, text=True, timeout=60)
        if (r.returncode == 0) != should_pass or expect not in r.stdout:
            failed.append(f'{name}: expected {"a pass" if should_pass else "a failure"} saying {expect!r}, got {r.stdout.strip()!r} {r.stderr.strip()!r}')
    if failed:
        sys.exit('\n'.join(failed))
    print('The probe passes a current certificate and rejects a stale one, one for another name, and one from another issuer')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
