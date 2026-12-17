"""Prove the stage conformance check refuses a release that breaks the runtime baseline. AP-4.4.2.

The probe runs against fake responses, handshakes, and searches, and the decision runs
against canned conftest output, so no network is needed.
Run from the repository root: python infra/kubernetes/runtime-baseline/test_conformance.py
"""
import datetime as dt, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import conformance, probe  # noqa: E402

BASELINE = yaml.safe_load(open(os.path.join(HERE, 'baseline.yaml'), encoding='utf-8'))
TODAY = dt.date(2028, 7, 18)
URL = 'https://portal-api.mt1-stage.kestrel.mil'
VALUES = {'interfaces': [{'service': 'portal-api', 'port': 8443, 'url': URL}], 'cors_origins': ['https://portal.mt1-stage.kestrel.mil']}
GOOD_HEADERS = [('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; img-src 'self' data:"),
                ('Strict-Transport-Security', 'max-age=31536000; includeSubDomains'), ('X-Content-Type-Options', 'nosniff'),
                ('Set-Cookie', 'session=abc; Path=/; Secure; HttpOnly; SameSite=Strict')]


def site(headers=GOOD_HEADERS, debug_status=404, error_body='{"error":"ref 7f3a"}', cors=None):
    def fetch(url, method='GET', headers_in=None, body=None):
        headers_in = headers_in or {}
        if any(url.endswith(p) for p in probe.DEBUG_PATHS):
            return probe.Response(debug_status, [], '')
        if body is not None:
            return probe.Response(400, [], error_body)
        out = list(headers)
        if 'Origin' in headers_in and cors:
            out.append(('Access-Control-Allow-Origin', cors(headers_in['Origin'])))
        return probe.Response(200, out, 'ok')
    return fetch


def tls(best=('TLSv1.3', 'TLS_AES_256_GCM_SHA384'), weak=None):
    return lambda host, port, profile: best if profile == 'default' else weak


def logs(count=3, fail=False):
    def splunk(query):
        if fail:
            raise OSError('search head unreachable')
        return count
    return splunk


def run(values=VALUES, fetch=None, handshake=None, splunk=None):
    return probe.probe(values, 'portal', 'v1.4.0', fetch or site(), handshake or tls(), splunk or logs())


failed = []


def expect(name, got, setting, status):
    ok = got[setting]['status'] == status
    print(f"{'ok' if ok else 'WRONG'}: {name}: {setting} is {got[setting]['status']}")
    if not ok:
        failed.append(name)


good = run()
for s in ('RB-11', 'RB-12', 'RB-13', 'RB-14', 'RB-15', 'RB-16', 'RB-17'):
    expect('a conforming release', good, s, 'pass')
expect('TLS 1.2 where KMP Section 1 does not allow it', run(handshake=tls(('TLSv1.2', 'ECDHE-RSA-AES256-GCM-SHA384'))), 'RB-11', 'fail')
expect('TLS 1.2 with a CNSA suite where allowed', run(values=dict(VALUES, tls12_allowed=True), handshake=tls(('TLSv1.2', 'ECDHE-RSA-AES256-GCM-SHA384'))), 'RB-11', 'pass')
expect('an AES-128 suite accepted', run(handshake=tls(weak=('TLSv1.2', 'ECDHE-RSA-AES128-GCM-SHA256'))), 'RB-11', 'fail')
expect('no TLS session at all', run(handshake=tls(best=None)), 'RB-11', 'not-evaluated')
expect('a third-party script source', run(fetch=site([h if h[0] != 'Content-Security-Policy' else (h[0], "default-src 'self'; frame-ancestors 'none'; script-src 'self' https://cdn.example.com") for h in GOOD_HEADERS])), 'RB-12', 'fail')
expect('framing allowed', run(fetch=site([h if h[0] != 'Content-Security-Policy' else (h[0], "default-src 'self'") for h in GOOD_HEADERS])), 'RB-12', 'fail')
expect('no HSTS', run(fetch=site([h for h in GOOD_HEADERS if h[0] != 'Strict-Transport-Security'])), 'RB-13', 'fail')
expect('a cookie without SameSite=Strict', run(fetch=site([h if h[0] != 'Set-Cookie' else (h[0], 'session=abc; Secure; HttpOnly; SameSite=Lax') for h in GOOD_HEADERS])), 'RB-14', 'fail')
expect('a wildcard CORS grant', run(fetch=site(cors=lambda o: '*')), 'RB-15', 'fail')
expect('the unlisted origin reflected', run(fetch=site(cors=lambda o: o)), 'RB-15', 'fail')
expect('a debug path answering', run(fetch=site(debug_status=200)), 'RB-17', 'fail')
expect('a stack trace in an error', run(fetch=site(error_body='Traceback (most recent call last):\n  File "app.py"')), 'RB-17', 'fail')
expect('events missing from Splunk', run(splunk=logs(0)), 'RB-16', 'fail')
expect('Splunk unreachable', run(splunk=logs(fail=True)), 'RB-16', 'not-evaluated')
expect('no interface with a URL', run(values={'interfaces': [{'service': 'x', 'port': 1}]}), 'RB-12', 'not-evaluated')

# The decision.
PROJECT = 'mt1/analyst-portal'
WAIVER = {'id': 'HW-900', 'kind': 'runtime', 'project': PROJECT, 'rules': ['RB-10'], 'expires': '2028-12-31'}
clean = [{'filename': 'Combined', 'namespace': 'runtime', 'successes': 9, 'failures': []}]
port = [{'filename': 'Combined', 'namespace': 'runtime', 'failures': [{'msg': 'RB-10: Service/portal-api exposes 9090/TCP'}]}]
missing = [{'filename': 'Combined', 'namespace': 'runtime', 'failures': [{'msg': "release: the release's copy is missing"}]}]


def decision(name, conftest, probed, waivers, want):
    got = conformance.decide(BASELINE, conftest, probed, waivers, PROJECT, TODAY)['decision']
    print(f"{'ok' if got == want else 'WRONG'}: {name}: {got}")
    if got != want:
        failed.append(name)


decision('a conforming release', clean, good, [], 'conforms')
decision('an unlisted port', port, good, [], 'block')
decision('an unlisted port under a runtime waiver', port, good, [WAIVER], 'conforms')
decision('a waiver for another project', port, good, [dict(WAIVER, project='mt2/signals')], 'block')
decision('an expired waiver', port, good, [dict(WAIVER, expires='2028-07-01')], 'block')
decision('a probe setting not evaluated', clean, dict(good, **{'RB-16': {'status': 'not-evaluated', 'detail': 'x'}}), [], 'block')
decision('a probe that reported nothing', clean, {}, [], 'block')
decision('the release copy missing', missing, good, [], 'block')
stage = {s['id'] for s in BASELINE['settings'] if s['enforced_by']['kind'] == 'stage'}
if stage != set(conformance.EVALUATORS):
    failed.append('evaluators')
    print(f'WRONG: the evaluators cover {sorted(conformance.EVALUATORS)}, the stage settings are {sorted(stage)}')
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print('the probe and the decision refuse every broken release')
