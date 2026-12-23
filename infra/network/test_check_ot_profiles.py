"""Prove check_ot_profiles.py rejects broken profiles, detections, reports, and records.

Each case edits a copy of ot-profiles.yaml, a detection file, or a report file, or adds a
re-profiling record, all written outside the repository, and runs the check on the
copies. The real files are never changed.
Run from the repository root: python infra/network/test_check_ot_profiles.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPL = os.path.join(ROOT, 'infra', 'splunk')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')

GOOD_RECORD = """change_record: CHG-2099-0007
site: os1
zones: [stations]
method: objects
learning_days: 0
expected:
  - { alert: VI:NEW-NODE, src: 10.40.2.20, dest: '' }
learned:
  - { alert: VI:NEW-NODE, src: 10.40.2.20, dest: '', closed_as: This is a change }
unexplained: []
completed: 2099-01-01
approved_by: [Fleet Operations, Security Team]
"""
MUTE = "  mutes:\n    - { alert: VI:PROC:NEW-VALUE, zone: stations, src: 10.40.2.10, dest: 10.40.1.10, reason: Test, change_record: CHG-2099-0001, review: 2099-01-01 }\n"

# Each case: (file, old, new), where file is reg, a detection or report file name, or
# record:<name> to add a re-profiling record whose text is new.
CASES = {
    'Guardian learning only the network': ('reg', '    process: [variables, variable values]\n', ''),
    'Dynamic phase switching': ('reg', '  phase_switching: two-phase\n', '  phase_switching: dynamic\n'),
    'a site with no profile': ('reg', '  - site: os2\n    status: learning\n    learning_from: DATE-PENDING\n    observed: []\n', ''),
    'an unknown profile status': ('reg', '  - site: os1\n    status: learning\n', '  - site: os1\n    status: tuned\n'),
    'a site protecting before the cycle': ('reg', '  - site: os1\n    status: learning\n    learning_from: DATE-PENDING\n    observed: []\n',
                                           '  - site: os1\n    status: protecting\n    window_days: 30\n    observed: [day-shift]\n    approved_by: [Fleet Operations, Security Team]\n'),
    'a short bench window': ('reg', '    window_days: 35\n', '    window_days: 10\n'),
    'a protecting switch one team approved': ('reg', '    protecting_from: DATE-PENDING\n    approved_by: [Fleet Operations, Security Team]\n', '    protecting_from: DATE-PENDING\n    approved_by: [Fleet Operations]\n'),
    'a live zone with no approach': ('reg', '    launch-recovery: strict\n', ''),
    'a security profile the sensors do not run': ('reg', '  security_profile: HIGH\n', '  security_profile: PARANOID\n'),
    'a process alert that is not one': ('reg', 'process_alerts: [VI:PROC:NEW-VAR,', 'process_alerts: [VI:NEW-ARP,'),
    'a profile that keeps unexplained hours': ('reg', '    excludes_unexplained: true\n', '    excludes_unexplained: false\n'),
    'a sigma the detection does not apply': ('reg', '    sigma: 4\n', '    sigma: 3\n'),
    'a presence share the detection does not apply': ('reg', '    always_on_share: 0.95\n', '    always_on_share: 0.9\n'),
    'a process context no conduit joins': ('reg', '  site-services: Site services, namely resolution, time, and admission\n', '  site-services: Site services, namely resolution, time, and admission\n  payload-workstation+stations: Recordings\n'),
    'a zone pair with no process named': ('reg', '  launch-recovery+stations: Launch and recovery sequencing\n', ''),
    'an alert routed away from the watch': ('reg', '  queue: fleet-operations-watch\n  detections:\n', '  queue: security-team\n  detections:\n'),
    'an alerting detection that does not exist': ('reg', '    - { name: Periodic ground segment conversation went silent,', '    - { name: Periodic conversation went silent,'),
    'a mute on a process alert in an aircraft zone': ('reg', '  mutes: []\n', MUTE),
    'a mute with no change record': ('reg', '  mutes: []\n', MUTE.replace('VI:PROC:NEW-VALUE, zone: stations', 'VI:NEW-LINK, zone: site-services').replace('CHG-2099-0001', 'none')),
    'a record using a method the register does not allow': ('reg', '  methods: [objects, zone-learning]\n', '  methods: [zone-learning]\n'),
    'a profile report missing a conduit': ('ot-profiles.yaml', '      | where match(rule, "^c[1235]-")\n      | bin _time span=1h\n      | stats count AS sessions sum(bytes) AS bytes BY _time rule',
                                           '      | where match(rule, "^c[12]-")\n      | bin _time span=1h\n      | stats count AS sessions sum(bytes) AS bytes BY _time rule'),
    'a profile report that keeps unexplained hours': ('ot-profiles.yaml', '[search `notable` NOT status_label="Closed - Explained" search_name IN ("Ground segment conversation rate', '[search `notable` search_name IN ("Ground segment conversation rate'),
    'a rate detection with no history floor': ('ot-baseline.yaml', 'where hours_seen>=168 AND', 'where hours_seen>=1 AND'),
    'a process detection missing a process alert': ('ot-baseline.yaml', 'index=ot type_id IN ("VI:PROC:NEW-VAR", "VI:PROC:NEW-VALUE",', 'index=ot type_id IN ("VI:PROC:NEW-VAR",'),
    'a detection that writes': ('ot-baseline.yaml', '      | table hour site process rule src_ip dest_ip app presence maintenance_window\n', '      | table hour site process rule src_ip dest_ip app presence maintenance_window\n      | outputlookup kestrel_silent.csv\n'),
    'a conduit alert without process context': ('ot-conduits.yaml', ', "Launch and recovery sequencing", like(zones, "%site-services%"), "Site services, namely resolution, time, and admission", isnull(zones), "Outside the zone model", true(), "Inside the ".zones." zone")\n      | eval maintenance_window=if(strftime(_time, "%a")="Tue" AND tonumber(strftime(_time, "%H"))>=2 AND tonumber(strftime(_time, "%H"))<6, "open", "closed")\n      | eval hour=relative_time(_time, "@h")\n      | stats earliest(_time) AS first_seen latest(_time) AS last_seen count values(type_id) AS alert_type values(maintenance_window) AS maintenance_window BY site process src_ip dest_ip protocol hour\n      | table first_seen last_seen site process alert_type src_ip dest_ip protocol maintenance_window count hour\n    severity: medium',
                                                  ', "Launch and recovery sequencing", true(), "Other")\n      | stats count BY src_ip dest_ip\n    severity: medium'),
    'a maintenance window the zone model does not set': ('ot-baseline.yaml', 'tonumber(strftime(_time, "%H"))<6, "open", "closed")\n      | eval hour=relative_time', 'tonumber(strftime(_time, "%H"))<8, "open", "closed")\n      | eval hour=relative_time'),
    'a record learning what was not expected': ('record:CHG-2099-0007', None, GOOD_RECORD.replace("closed_as: This is a change }\nunexplained", "closed_as: This is a change }\n  - { alert: VI:NEW-LINK, src: 10.40.2.20, dest: 10.40.1.10, closed_as: This is a change }\nunexplained")),
    'a record with unexplained objects': ('record:CHG-2099-0007', None, GOOD_RECORD.replace('unexplained: []', "unexplained:\n  - { alert: VI:NEW-LINK, src: 10.40.2.99, dest: 10.40.1.10 }")),
    'a record named for no change record': ('record:CHG-2099-0008', None, GOOD_RECORD),
    'a zone left learning too long': ('record:CHG-2099-0007', None, GOOD_RECORD.replace('method: objects\nlearning_days: 0', 'method: zone-learning\nlearning_days: 30')),
    'a record one team approved': ('record:CHG-2099-0007', None, GOOD_RECORD.replace('approved_by: [Fleet Operations, Security Team]', 'approved_by: [Fleet Operations]')),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (target, old, new) in CASES.items():
        case = os.path.join(tmp, str(len(os.listdir(tmp))))
        det, rep, rec = (os.path.join(case, d) for d in ('det', 'rep', 'rec'))
        shutil.copytree(os.path.join(SPL, 'detections'), det)
        shutil.copytree(os.path.join(SPL, 'reports'), rep)
        os.makedirs(rec)
        regp = os.path.join(case, 'ot-profiles.yaml')
        texts = {regp: read(os.path.join(HERE, 'ot-profiles.yaml'))}
        if target == 'reg':
            path = regp
        elif target.startswith('record:'):
            path = os.path.join(rec, target.split(':')[1] + '.yaml')
            texts[path] = ''
        else:
            path = os.path.join(det if os.path.exists(os.path.join(det, target)) and target != 'ot-profiles.yaml' else rep, target)
            texts[path] = read(path)
        if old is None:
            texts[path] = new
        else:
            assert texts[path].count(old) == 1, f'{name}: the case does not match {target} exactly once'
            texts[path] = texts[path].replace(old, new)
        for p, t in texts.items():
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(t)
        if not target.startswith('record:'):
            with open(os.path.join(rec, 'CHG-2099-0007.yaml'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(GOOD_RECORD)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_profiles.py'), regp, det, rep, rec], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    # A good record beside the real files passes, so the cases above fail for their own reason.
    case = os.path.join(tmp, 'good')
    os.makedirs(case)
    with open(os.path.join(case, 'CHG-2099-0007.yaml'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(GOOD_RECORD)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_profiles.py'), os.path.join(HERE, 'ot-profiles.yaml'), '', '', case], capture_output=True, text=True)
    if r.returncode:
        failed.append('a good re-profiling record')
        print(r.stdout)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_ot_profiles.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real register')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken setups rejected, and the real ones accepted')
