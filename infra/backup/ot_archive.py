"""File fleet equipment captures into the version archive, and choose a restore target.
RC-1.4.1 to RC-1.4.3, under infra/backup/ot-captures.yaml.

The archive's index is a JSON lines file beside the captures in the staging share, so it
travels with them into the dc-ot-captures Veeam job. Three commands:

  file    Record a capture as the asset's next version, with its SHA-256, window, change
          record, and who took it. It refuses a class with no capture method, an asset
          the OT device register does not hold, a change that is neither a change record
          nor a fleet patch, and a capture outside the maintenance window, unless the
          operations lead authorized an emergency capture.
  good    Mark a version known good once the window's post-window checks passed with it.
  target  Name the version a restore loads: the newest known-good version, or the version
          asked for, which must itself be known good. The latest capture is not the
          default, since the change it recorded may be the fault.

Run from the repository root:
    python infra/backup/ot_archive.py file INDEX ASSET FILE --at YYYY-MM-DDTHH:MM --change ID --by NAME [--emergency-by NAME]
    python infra/backup/ot_archive.py good INDEX ASSET VERSION
    python infra/backup/ot_archive.py target INDEX ASSET [--version N]
It exits 0 on success, 1 on bad input, and 2 when it refuses.
"""
import argparse, datetime as dt, hashlib, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHANGE = re.compile(r'^(CHG-\d{4}-\d{4}|FP-\d{4}-\d{3})$')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def config():
    reg = load('infra', 'backup', 'ot-captures.yaml')
    devices = {d['id']: d['class'] for d in load('infra', 'identity', 'ot-devices.yaml')['devices']}
    window = load('infra', 'network', 'ot-zones.yaml')['schedules'][reg['window']]['weekly']
    patches = {p['id'] for p in load('infra', 'vpmp', 'fleet-patches.yaml')['patches']}
    return reg, devices, window, patches


def in_window(at, window):
    """True when the time falls inside a weekly window, given as day: [HH:MM-HH:MM]."""
    for day, spans in window.items():
        if at.strftime('%A').lower() != day:
            continue
        for span in spans:
            start, end = (dt.time.fromisoformat(t) for t in span.split('-'))
            if start <= at.time() < end:
                return True
    return False


def read(index):
    if not os.path.exists(index):
        return []
    return [json.loads(line) for line in open(index, encoding='utf-8') if line.strip()]


def write(index, rows):
    with open(index, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + '\n')


def refuse(msg):
    print(f'refused: {msg}')
    return 2


def file_capture(index, asset, path, at, change, by, emergency_by=None, cfg=None):
    reg, devices, window, patches = cfg or config()
    cls = devices.get(asset)
    methods = {c['class']: c for c in reg['captures']}
    if cls is None:
        return refuse(f'{asset} is not a device in the OT device register')
    if cls not in methods:
        return refuse(f'{cls} has no capture method, so {asset} is not captured here')
    if not CHANGE.match(change):
        return refuse(f'{change} is neither a change record nor a fleet patch')
    if change.startswith('FP-') and change not in patches:
        return refuse(f'{change} is not a fleet patch in fleet-patches.yaml')
    if not in_window(at, window):
        lead = reg['restoration']['emergency']['authorized_by']
        if emergency_by != lead:
            return refuse(f'{at:%Y-%m-%d %H:%M} is outside the maintenance window, and only {lead} may authorize an emergency capture')
    rows = read(index)
    version = 1 + max([r['version'] for r in rows if r['asset'] == asset] or [0])
    sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    row = {'asset': asset, 'class': cls, 'version': version, 'captured': at.isoformat(timespec='minutes'),
           'window': not emergency_by, 'change': change, 'captured_by': by, 'sha256': sha, 'known_good': False}
    if emergency_by:
        row['emergency_by'] = emergency_by
    missing = [f for f in reg['record_fields'] if f not in row]
    if missing:
        return refuse(f'the record lacks {missing}')
    write(index, rows + [row])
    print(f'{asset} version {version} filed from {change}, not yet known good')
    return 0


def mark_good(index, asset, version):
    rows = read(index)
    hit = [r for r in rows if r['asset'] == asset and r['version'] == version]
    if not hit:
        return refuse(f'{asset} has no version {version}')
    hit[0]['known_good'] = True
    write(index, rows)
    print(f'{asset} version {version} is known good')
    return 0


def target(index, asset, version=None):
    rows = [r for r in read(index) if r['asset'] == asset]
    good = [r for r in rows if r['known_good']]
    if version is not None:
        hit = [r for r in rows if r['version'] == version]
        if not hit:
            return refuse(f'{asset} has no version {version}')
        if not hit[0]['known_good']:
            return refuse(f'{asset} version {version} never passed its post-window checks')
        pick = hit[0]
    elif not good:
        return refuse(f'{asset} has no known-good version to restore')
    else:
        pick = max(good, key=lambda r: r['version'])
    print(json.dumps({'asset': asset, 'version': pick['version'], 'sha256': pick['sha256'], 'change': pick['change']}))
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('file')
    for name in ('index', 'asset', 'file'):
        f.add_argument(name)
    for name in ('--at', '--change', '--by'):
        f.add_argument(name, required=True)
    f.add_argument('--emergency-by')
    g = sub.add_parser('good')
    g.add_argument('index')
    g.add_argument('asset')
    g.add_argument('version', type=int)
    t = sub.add_parser('target')
    t.add_argument('index')
    t.add_argument('asset')
    t.add_argument('--version', type=int)
    a = ap.parse_args(argv)
    if a.cmd == 'file':
        try:
            at = dt.datetime.fromisoformat(a.at)
        except ValueError:
            print(f'{a.at} is not a time')
            return 1
        if not os.path.isfile(a.file):
            print(f'{a.file} does not exist')
            return 1
        return file_capture(a.index, a.asset, a.file, at, a.change, a.by, a.emergency_by)
    if a.cmd == 'good':
        return mark_good(a.index, a.asset, a.version)
    return target(a.index, a.asset, a.version)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
