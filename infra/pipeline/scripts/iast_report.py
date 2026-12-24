"""Turn the stage agent's interactive findings for one build into a SARIF log. AP-3.2.2.

After a DAST or API security scan of a stage build, the iast-results job reads the
vulnerabilities Contrast Assess recorded for that application in the QA environment
while the scan ran, from the TeamServer, and writes them as SARIF. The findings run
(infra/findings/aggregate.py) reads SARIF from the Contrast tool, so each finding joins
the unified list with its CWE and the VPMP tier the DAST findings take. Each result
carries what the agent saw from inside the process: the route the request reached, the
code location of the vulnerable call, and the data flow from source to sink. A finding
the scan did not exercise in this run is left out, since this log covers one build.

The job sets CONTRAST_STAGE_TOKEN to one JSON object (API key, Authorization value,
organization ID) read from the vault. The TeamServer endpoint and the trace field names
are confirmed against its release on a live system.

Run in a job: python3.12 iast_report.py TEAMSERVER_URL APPLICATION SINCE_ISO OUT.sarif
"""
import json, os, sys, urllib.parse, urllib.request

SEVERITY = {'CRITICAL': 'error', 'HIGH': 'error', 'MEDIUM': 'warning', 'LOW': 'note', 'NOTE': 'note'}


def sarif(app, traces):
    rules, results = {}, []
    for t in traces:
        rid = t['rule_name']
        rules.setdefault(rid, {'id': rid, 'properties': {'tags': [f"external/cwe/cwe-{t['cwe']}"] if t.get('cwe') else []}})
        frame = (t.get('events') or [{}])[-1]
        loc = {'physicalLocation': {'artifactLocation': {'uri': frame.get('file', 'unknown')},
                                    'region': {'startLine': int(frame.get('line') or 1)}}}
        flow = [{'location': {'physicalLocation': {'artifactLocation': {'uri': e.get('file', 'unknown')},
                                                   'region': {'startLine': int(e.get('line') or 1)}},
                              'message': {'text': e.get('type', 'step')}}} for e in t.get('events') or []]
        results.append({'ruleId': rid, 'level': SEVERITY.get(str(t.get('severity', '')).upper(), 'warning'),
                        'message': {'text': f"{t.get('title', rid)}, reached through {t.get('request', 'an unrecorded request')}"},
                        'locations': [loc],
                        'codeFlows': [{'threadFlows': [{'locations': flow}]}] if flow else [],
                        'partialFingerprints': {'contrastTrace': t['uuid']}})
    return {'version': '2.1.0', '$schema': 'https://json.schemastore.org/sarif-2.1.0.json',
            'runs': [{'tool': {'driver': {'name': 'Contrast', 'informationUri': 'https://docs.contrastsecurity.com/', 'rules': list(rules.values())}},
                      'automationDetails': {'id': f'iast/{app}/'}, 'results': results}]}


def fetch(url, app, since):
    cred = json.loads(os.environ['CONTRAST_STAGE_TOKEN'])
    q = urllib.parse.urlencode({'appName': app, 'environments': 'QA', 'lastTimeAfter': since, 'expand': 'events,request'})
    req = urllib.request.Request(f"{url.rstrip('/')}/api/ng/{cred['organization']}/traces/filter?{q}",
                                 headers={'API-Key': cred['api_key'], 'Authorization': cred['authorization'], 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r).get('traces') or []


def main(url, app, since, out):
    json.dump(sarif(app, fetch(url, app, since)), open(out, 'w', encoding='utf-8'), indent=2)


if __name__ == '__main__':
    main(*sys.argv[1:5])
