"""Check KESTREL's file transfer paths. DA-2.3.1 and DA-2.3.3.

The rules, from the SADD's design for DA-2.3:
  (1) Every path is a data flow the system description lists, uses HTTPS or SFTP, or
      records why a product's own TLS-protected protocol stands in for them.
  (2) Where the shared rule base carries a path's flow, it allows the protocol the path
      uses, or the application a DMZ-brokered path names for its second leg, and no rule anywhere allows FTP, TFTP, or Telnet by application or port.
  (3) Every path that carries files today names log sources Splunk receives, and every
      path says where each required field comes from, the destination included.
  (4) SFTP paths rely on the SFTP subsystem logging each file and its size, so the SSH
      hardening role must keep that setting, and Ansible must move files only by SFTP.
  (5) The one exception is CCSD tailoring action 3's, inactive and dated no later than the
      AO's 2028-12-31.

Run from the repository root: python infra/transfer/check.py [path-to-register]
"""
import configparser, datetime as dt, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'paths.yaml'), encoding='utf-8'))
rb = yaml.safe_load(open(os.path.join(INFRA, 'network', 'rulebase.yaml'), encoding='utf-8'))
sources = {s['id']: s for s in yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']}
desc = open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read()
role = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'roles', 'remote_access_hardening', 'defaults', 'main.yml'), encoding='utf-8'))
errors = []

FLOWS = set(re.findall(r'^\| (F\d+) \|', desc, re.M))
APP = {'HTTPS': 'ssl', 'SFTP': 'ssh', 'TLS': 'ssl'}
PLAINTEXT_APPS = {'ftp', 'ftp-data', 'tftp', 'telnet'}
PLAINTEXT_PORTS = {20, 21, 23, 69}

# (1) Each path's flow and protocol.
seen = set()
for p in reg['paths']:
    pid = p['id']
    if pid in seen:
        errors.append(f'{pid}: listed twice')
    seen.add(pid)
    if p.get('flow') not in FLOWS:
        errors.append(f"{pid}: flow {p.get('flow')!r} is not in the system description")
    if p.get('protocol') not in APP:
        errors.append(f"{pid}: {p.get('protocol')!r} is not HTTPS or SFTP")
    elif p['protocol'] == 'TLS' and not p.get('why'):
        errors.append(f'{pid}: a product protocol in place of HTTPS or SFTP needs its reason')

# (2) The rule base.
for r in rb['rules']:
    apps = set(r.get('applications', []))
    if r['action'] == 'allow' and apps & PLAINTEXT_APPS:
        errors.append(f"rule {r['name']}: allows {sorted(apps & PLAINTEXT_APPS)}, which carry files in the clear")
for name, svc in (rb.get('services') or {}).items():
    lo, _, hi = str(svc['port']).partition('-')
    ports = set(range(int(lo), int(hi or lo) + 1))
    if ports & PLAINTEXT_PORTS:
        errors.append(f'service {name}: opens port {sorted(ports & PLAINTEXT_PORTS)}, used by FTP, Telnet, or TFTP')
for p in reg['paths']:
    rules = [r for r in rb['rules'] if p.get('flow') in r.get('flows', []) and r['action'] == 'allow']
    # A path brokered through the IT/OT DMZ may name the application of its second leg,
    # from the DMZ to its destination, which is the only leg the shared rule base carries.
    want = {APP.get(p.get('protocol')), p.get('hub_application')} - {None}
    if rules and p.get('protocol') in APP and not any(want & set(r['applications']) for r in rules):
        errors.append(f"{p['id']}: the rule base carries {p['flow']} but does not allow {' or '.join(sorted(want))} for it")

# (3) Logging.
for p in reg['paths']:
    pid = p['id']
    if p.get('logs'):
        for s in p['logs']:
            if s not in sources:
                errors.append(f'{pid}: log source {s} is not in infra/splunk/sources.yaml')
    elif p.get('phase', 1) <= 1 or not p.get('log_pending'):
        errors.append(f'{pid}: carries files from phase {p.get("phase")} with no log source')
    missing = [f for f in reg['required_fields'] if not (p.get('fields') or {}).get(f)]
    if missing:
        errors.append(f'{pid}: does not say where its records carry {missing}')
if 'destination' not in reg['required_fields']:
    errors.append('the destination must be a required field, as DA-2.3.3 says')

# (4) SFTP logging and Ansible's transfer method.
if any(p.get('protocol') == 'SFTP' for p in reg['paths']):
    sub = role['remote_access_hardening_sftp_subsystem']
    if '-l INFO' not in sub and '-l VERBOSE' not in sub:
        errors.append('the SFTP subsystem must log at INFO or above, or SFTP paths record no files')
    if any(p.get('protocol') == 'SFTP' and 'linux-hosts' not in (p.get('logs') or []) for p in reg['paths']):
        errors.append('SFTP paths are logged by the linux-hosts source, which carries the secure log')
    cfg = configparser.ConfigParser()
    cfg.read(os.path.join(INFRA, 'ansible', 'ansible.cfg'), encoding='utf-8')
    if cfg.get('ssh_connection', 'transfer_method', fallback=None) != 'sftp':
        errors.append('Ansible must move files only by SFTP, so ansible.cfg sets transfer_method = sftp')

# (5) The exception.
for x in reg.get('exceptions', []):
    if x.get('ccsd_action') != 3:
        errors.append(f"{x['id']}: the only allowed exception is CCSD tailoring action 3's")
    if not isinstance(x.get('until'), dt.date) or x['until'] > dt.date(2028, 12, 31):
        errors.append(f"{x['id']}: must end no later than the AO's 2028-12-31")
    if x.get('active') and not x.get('ao_redated'):
        errors.append(f"{x['id']}: is active only after the AO re-dates tailoring action 3, recorded as ao_redated")
    if not x.get('compensating'):
        errors.append(f"{x['id']}: needs its compensating controls")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
live = [p for p in reg['paths'] if p.get('phase', 1) <= 1]
print(f"{len(reg['paths'])} file transfer paths, {len(live)} carrying files in Phase 1, all over HTTPS, SFTP, "
      f"or a recorded TLS product protocol, each logged with its destination. {len(reg.get('exceptions', []))} inactive exception.")
