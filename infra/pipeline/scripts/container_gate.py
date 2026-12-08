"""The container scan gate. AP-2.5.2.

Reads a GitLab Container Scanning report and fails when the image has a Critical or High
finding that no current acceptance in infra/policy/vulnerability-exceptions.yaml covers.
The image is signed only after this passes, so an image that fails cannot be admitted.

Usage: python container_gate.py REPORT IMAGE [EXCEPTIONS] [--today YYYY-MM-DD]
IMAGE is the image as pushed, such as artifactory.kestrel.mil/platform/portal@sha256:...
"""
import argparse, datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'policy', 'vulnerability-exceptions.yaml')

a = argparse.ArgumentParser()
a.add_argument('report'); a.add_argument('image'); a.add_argument('exceptions', nargs='?', default=DEFAULT)
a.add_argument('--today', default=dt.date.today().isoformat())
args = a.parse_args()
today = dt.date.fromisoformat(args.today)
report = json.load(open(args.report, encoding='utf-8'))
ex = yaml.safe_load(open(args.exceptions, encoding='utf-8'))
repo = re.split(r'[@:]', args.image.split('/', 1)[1] if '/' in args.image else args.image)[0]
threshold = set(ex['threshold'])

accepted = {(e['image'], e['cve']) for e in ex.get('accepted') or [] if dt.date.fromisoformat(str(e['expires'])) >= today}
blocking = []
for v in report.get('vulnerabilities', []):
    if v['severity'] not in threshold:
        continue
    cves = [i['value'] for i in v['identifiers'] if i['type'] == 'cve'] or [v['identifiers'][0]['value']]
    if not any((repo, c) in accepted for c in cves):
        pkg = v['location'].get('dependency', {})
        blocking.append(f"{v['severity']:8} {cves[0]:18} {pkg.get('package', {}).get('name', '?')} {pkg.get('version', '')}")

if blocking:
    print(f'{args.image}: {len(blocking)} finding(s) at or above the threshold with no current acceptance')
    print('\n'.join(sorted(blocking)))
    sys.exit(1)
print(f'{args.image}: no unaccepted Critical or High finding')
