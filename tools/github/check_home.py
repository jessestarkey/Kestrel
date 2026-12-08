"""Check that the wiki Home page shows each plan's current version.

Home lists each governing plan with its status. Every Draft, Approved, amended, or Version
it names must be the version in that plan's own Document Control table, so the page never
lags a revision.

Run from the kestrel repo root: python tools/github/check_home.py [home.md]
"""
import os, re, sys

WIKI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiki')
home = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(WIKI, 'Home.md'), encoding='utf-8').read()
errors, checked = [], 0
for page, status in re.findall(r'^\| \[[^\]]+\]\(([A-Za-z-]+)\) \| [^|]+ \| ([^|]+) \|', home, re.M):
    path = os.path.join(WIKI, f'{page}.md')
    if not os.path.exists(path):
        errors.append(f'{page}: Home links a page that does not exist')
        continue
    m = re.search(r'^\| [A-Za-z/ ]*Version \| ([0-9][0-9.]*) \|', open(path, encoding='utf-8').read(), re.M)
    named = re.findall(r'(?:Draft|Approved|amended|Version) ([0-9][0-9.]*)', status)
    if not m or not named:
        continue
    checked += 1
    if named[-1] != m.group(1):
        errors.append(f'{page}: Home says {named[-1]}, but the plan is at {m.group(1)}')
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{checked} plans on Home show their current version')
