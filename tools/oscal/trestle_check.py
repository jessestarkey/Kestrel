"""Load KESTREL's OSCAL SSP with compliance-trestle and check it against its sources.
GV-5.3.4.

NIST's schema, through validate.py, confirms the file's structure. This check loads the
file with compliance-trestle, the OSCAL tool the Security Implementation Plan selects,
which parses it into typed OSCAL models and rejects anything they cannot hold. It then
confirms the plan carries one implemented requirement for every control in the SCTM,
and that its metadata version is the SSP version the build last wrote.

Usage (from the kestrel repo root, with compliance-trestle installed):
    python tools/oscal/trestle_check.py
"""
import os, pathlib, re, sys

from trestle.oscal.ssp import SystemSecurityPlan

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'docs', '06-ssp', 'kestrel-ssp.oscal.json'))
ssp = SystemSecurityPlan.oscal_read(path)
errors = []

sctm = open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
total = int(re.search(r'^\| \*\*Total\*\* \| \*\*(\d+)\*\* \|', sctm, re.M).group(1))
reqs = ssp.control_implementation.implemented_requirements
if len(reqs) != total:
    errors.append(f'the plan carries {len(reqs)} implemented requirements, but the SCTM selects {total} controls')
if len({r.control_id for r in reqs}) != len(reqs):
    errors.append('a control has more than one implemented requirement')

build = open(os.path.join(ROOT, 'tools', 'ssp', 'build.py'), encoding='utf-8').read()
version = re.search(r"^VERSION, DATE = '([^']+)'", build, re.M).group(1)
if ssp.metadata.version != version:
    errors.append(f'the plan is version {ssp.metadata.version}, but the build is at {version}: rebuild it')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'trestle loads the plan as OSCAL, version {version}, '
      f'{len(reqs)} implemented requirements matching the SCTM')
