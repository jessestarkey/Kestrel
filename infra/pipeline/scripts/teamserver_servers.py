"""Export the TeamServer's server list for the RASP coverage report. AP-5.9.1.

The rasp-coverage job runs this on the release runner. CONTRAST_AUDIT_TOKEN holds the
read-only audit user's API key, its Authorization value, and the organization ID, as one
JSON object the job reads from Platform Prod's vault. The script writes each server's name
and last activity, which coverage.py compares with the running pods. The TeamServer
reports last activity in epoch milliseconds, so it is written as an ISO time. The endpoint
and field names are confirmed against the TeamServer release on a live system.

Run in a job: python3.12 teamserver_servers.py TEAMSERVER_URL OUT.json
"""
import datetime as dt, json, os, sys, urllib.request


def rows(page):
    out = []
    for s in page.get('servers') or []:
        ms = s.get('last_activity') or s.get('lastActivity') or 0
        out.append({'name': s.get('name'), 'last_activity': dt.datetime.fromtimestamp(int(ms) / 1000, dt.timezone.utc).isoformat().replace('+00:00', 'Z')})
    return out


def main(url, out):
    cred = json.loads(os.environ['CONTRAST_AUDIT_TOKEN'])
    req = urllib.request.Request(f"{url.rstrip('/')}/api/ng/{cred['organization']}/servers",
                                 headers={'API-Key': cred['api_key'], 'Authorization': cred['authorization'], 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        page = json.load(r)
    json.dump({'servers': rows(page)}, open(out, 'w', encoding='utf-8'), indent=2)


if __name__ == '__main__':
    main(*sys.argv[1:3])
