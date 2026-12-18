"""Check each runtime secret audit disposition. AP-5.8.2, under ASP Section 6.

The rules are in infra/identity/secret-dispositions/TEMPLATE.yaml. A record still open
needs only its finding. A closed record must meet every rule for its class.

Run from the repository root: python infra/identity/check_secret_dispositions.py [dir]
"""
import datetime as dt, glob, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EXPOSED = {'literal-env', 'unvaulted-secret', 'image-layer'}
CLASSES = EXPOSED | {'unissued', 'unmounted-object', 'idle'}
ACTIONS = {'literal-env': {'rotate'}, 'unvaulted-secret': {'rotate'}, 'image-layer': {'rotate'},
           'idle': {'retire'}, 'unissued': {'retire', 'register'}, 'unmounted-object': {'remount', 'register'}}


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def judge(rec, registered):
    errs = []
    f = rec.get('finding') or {}
    if f.get('class') not in CLASSES or not f.get('spoke') or not f.get('where') or not f.get('raised'):
        return ['the finding needs a known class, its spoke, where it was, and the date it was raised']
    if not rec.get('closed'):
        return errs
    cls, act = f['class'], rec.get('action')
    if act not in ACTIONS[cls]:
        errs.append(f"a {cls} finding closes by {' or '.join(sorted(ACTIONS[cls]))}, not {act}")
    ver = rec.get('verified') or {}
    if not (ver.get('date') and ver.get('by') and ver.get('how')):
        errs.append('the consumer must be verified, with the date, the person, and how')
    if act == 'rotate':
        rot, rev = rec.get('rotated') or {}, rec.get('revoked') or {}
        if not (rot.get('date') and rot.get('by')) or not (rev.get('date') and rev.get('how')):
            errs.append('an exposed credential is rotated and its old value revoked, never only deleted')
        elif ver.get('date') and day(ver['date']) < day(rot['date']):
            errs.append('the consumer was verified before the rotation it is meant to confirm')
        if rot.get('by') and rot.get('by') == ver.get('by'):
            errs.append('the person who rotated it cannot also verify it')
        if rec.get('moved_to') not in registered:
            errs.append(f"the consumer must move to a registered vault secret, and {rec.get('moved_to')} is not one")
    if act == 'retire' and f['where'].rsplit('/', 1)[-1] in registered:
        errs.append('a retired secret must leave the register')
    if act == 'register' and f['where'].rsplit('/', 1)[-1] not in registered:
        errs.append('a secret closed by registering it must be in the register')
    if ver.get('date') and day(rec['closed']) < day(ver['date']):
        errs.append('the record closed before its consumer was verified')
    return errs


def main(d):
    registered = {s['name'] for s in yaml.safe_load(open(os.path.join(HERE, 'secrets.yaml'), encoding='utf-8'))['secrets']}
    errors, n = [], 0
    for path in sorted(glob.glob(os.path.join(d, '*.yaml'))):
        rec = yaml.safe_load(open(path, encoding='utf-8'))
        if os.path.basename(path) == 'TEMPLATE.yaml':
            continue
        n += 1
        errors += [f'{os.path.basename(path)}: {e}' for e in judge(rec, registered)]
    if errors:
        sys.exit('\n'.join(errors))
    print(f'{n} runtime secret dispositions, each closed under ASP Section 6')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'secret-dispositions'))
