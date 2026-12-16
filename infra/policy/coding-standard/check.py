"""Check KESTREL's secure coding standard. AP-2.2.1, AP-2.2.3, and AP-2.2.4.

The rules:
  (1) The standard approves the same languages as the ASP's table, and is reviewed each
      year.
  (2) Every prohibited entry appears word for word in the ASP's Prohibited list, the list
      has no entry the standard lacks, and each entry names what enforces it.
  (3) Every Semgrep rule an entry names exists, carries that entry's ID, and is ERROR, so
      GitLab reports it as High and the approval policy holds the merge. Every rule in the
      file belongs to an entry.
  (4) The program ruleset passes the rules file to Advanced SAST, its additional-languages
      job, and the Semgrep analyzer, keeping each one's default rules.
  (5) Every error handling rule names how it is verified.
  (6) The native build template sets each profile's flags as the standard states them, and
      each profile requires only properties binary_hardening.py can verify.

Run from the repository root: python infra/policy/coding-standard/check.py [standard] [rules] [ruleset]
"""
import os, sys, tomllib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
args = sys.argv[1:] + [None] * 3
std = yaml.safe_load(open(args[0] or os.path.join(HERE, 'standard.yaml'), encoding='utf-8'))
rules = yaml.safe_load(open(args[1] or os.path.join(INFRA, 'gitlab', 'semgrep', 'coding-standard.yml'), encoding='utf-8'))['rules']
ruleset = tomllib.load(open(args[2] or os.path.join(INFRA, 'gitlab', 'sast-ruleset.toml'), 'rb'))
asp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
sys.path.insert(0, os.path.join(INFRA, 'pipeline', 'scripts'))
from binary_hardening import PROPERTIES  # noqa: E402
errors = []

# (1) Languages and the review cycle.
table = asp.split('| Language | Use |')[1].split('\n\n')[0]
approved = set()
for row in table.splitlines()[2:]:
    approved |= {x.strip() for x in row.split('|')[1].split(' or ')}
langs = {e.get('language') for e in std.get('languages', [])}
for lang in sorted(approved ^ langs):
    errors.append(f'{lang}: the standard and the ASP do not approve the same languages')
if std.get('review_cycle') != 'Periodic (Annual)':
    errors.append('the standard must be reviewed each year')

# (2) The prohibited list and the ASP.
section = asp.split('**Prohibited.**')[1].split('\n\n**')[0]
bullets = [b[2:].strip() for b in section.strip().splitlines() if b.startswith('- ')]
entries = std.get('prohibited', [])
for e in entries:
    if e.get('asp') not in bullets:
        errors.append(f"{e.get('id')}: its text is not in the ASP's Prohibited list")
    if not e.get('enforced_by'):
        errors.append(f"{e.get('id')}: names nothing that enforces it")
for b in bullets:
    if b not in {e.get('asp') for e in entries}:
        errors.append(f'the ASP prohibits "{b}", which the standard does not list')

# (3) The Semgrep rules.
by_id = {r['id']: r for r in rules}
named = {}
for e in entries + std.get('error_handling', []):
    for k in ('enforced_by', 'verified_by'):
        for rid in (e.get(k) or {}).get('semgrep', []):
            named.setdefault(rid, set()).add(e['id'])
for rid, owners in sorted(named.items()):
    r = by_id.get(rid)
    if not r:
        errors.append(f'{rid}: named by {sorted(owners)}, but not in the rules file')
    elif r.get('metadata', {}).get('kestrel_standard') not in owners:
        errors.append(f'{rid}: its metadata names {r.get("metadata", {}).get("kestrel_standard")}, not {sorted(owners)}')
for rid, r in by_id.items():
    if rid not in named:
        errors.append(f'{rid}: in the rules file, but no standard entry names it')
    if r.get('severity') != 'ERROR':
        errors.append(f'{rid}: must be ERROR, so GitLab reports it as High')

# (4) The program ruleset.
for analyzer in ('gitlab-advanced-sast', 'gitlab-advanced-sast-ext', 'semgrep'):
    a = ruleset.get(analyzer, {})
    files = [p.get('value') for p in a.get('passthrough', []) if p.get('type') == 'file']
    if '.gitlab/kestrel-coding-standard.yml' not in files or a.get('keepdefaultrules') is not True:
        errors.append(f'{analyzer}: the ruleset must add the coding standard file and keep the default rules')

# (5) Error handling.
for e in std.get('error_handling', []):
    if not e.get('rule') or not e.get('verified_by'):
        errors.append(f"{e.get('id')}: needs its rule and how it is verified")

# (6) The native build template.
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'native-hardening.gitlab-ci.yml'), encoding='utf-8').read()
jobs = yaml.safe_load(tpl)
prof = std['build_hardening']['profiles']
c = prof['c']
want = {
    ('.native-build-c', 'CFLAGS'): f"{c['cflags']} {c['executable'].split()[0]}",
    ('.native-build-c', 'CXXFLAGS'): f"{c['cflags']} {c['executable'].split()[0]}",
    ('.native-build-c', 'LDFLAGS'): f"{c['executable'].split()[1]} {c['ldflags']}",
    ('.native-build-go', 'GOFLAGS'): prof['go']['goflags'],
    ('.native-build-go-cgo', 'GOFLAGS'): prof['go-cgo']['goflags'],
}
for (job, var), value in want.items():
    if jobs.get(job, {}).get('variables', {}).get(var) != value:
        errors.append(f'{job}: {var} differs from the standard')
if f"cargo clippy --locked --all-targets -- {prof['rust']['clippy']}" not in jobs.get('.native-build-rust', {}).get('before_script', []):
    errors.append('.native-build-rust: must deny the lint the standard names')
if 'binary_hardening.py --profile "$NATIVE_PROFILE"' not in tpl:
    errors.append('the template must verify each produced binary')
for name, p in prof.items():
    bad = set(p.get('required', [])) - set(PROPERTIES)
    if bad or not p.get('required'):
        errors.append(f'{name}: requires {sorted(bad) or "nothing"}, which the verifier cannot check')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'The coding standard approves {len(langs)} languages, prohibits {len(entries)} patterns with {len(by_id)} rules, '
      f'sets {len(std.get("error_handling", []))} error handling rules, and hardens {len(prof)} native build profiles')
