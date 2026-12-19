"""Prove check_public.py accepts a sound register and rejects broken copies. DA-1.7.3.

The committed item is cleared but not yet posted, so the sound sample also posts it on
dated reviews, 60 days before the demo clock, to exercise the posting and recheck rules.
Copies and altered content are written outside the repository.
Run from the repository root: python tools/privacy/test_check_public.py
"""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_public.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'public-content.yaml'), encoding='utf-8'))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()
LISTING = open(os.path.join(ROOT, BASE['items'][0]['content']), encoding='utf-8').read()


def d(days):
    return (CLOCK + datetime.timedelta(days=days)).isoformat()


def posted(data):
    data['posters'][0].update(designated=d(-90), briefed=d(-80))
    it = data['items'][0]
    for r in it['reviews']:
        r['date'] = d(-70)
    it['posted'] = d(-60)
    return data


def content(text):
    path = os.path.join(TMP, 'content.md')
    open(path, 'w', encoding='utf-8').write(text)
    return path


CASES = {
    'a poster designated by someone else': lambda x: x['posters'][0].update(designated_by='Marcus Oyelaran, ISSM'),
    'an item from an undesignated poster': lambda x: x['items'][0].update(poster='Someone Else'),
    'no OPSEC review': lambda x: x['items'][0]['reviews'].pop(0),
    'a foreign disclosure review that did not clear': lambda x: x['items'][0]['reviews'][1].update(result='withheld'),
    'a review by the wrong person': lambda x: x['items'][0]['reviews'][0].update(by='Jordan Ellery'),
    'a review after posting': lambda x: x['items'][0]['reviews'][1].update(date=d(-50)),
    'a poster briefed after posting': lambda x: x['posters'][0].update(briefed=d(-30)),
    'a CUI marking in the content': lambda x: x['items'][0].update(content=content(LISTING + '\nCUI\n')),
    'an internal host name in the content': lambda x: x['items'][0].update(content=content(LISTING + '\nSee confluence.kestrel.mil.\n')),
    'a private address in the content': lambda x: x['items'][0].update(content=content(LISTING + '\nHost 10.20.30.40.\n')),
    "a program member's name in the content": lambda x: x['items'][0].update(content=content(LISTING + '\nContact Marcus Oyelaran.\n')),
    'a recheck past due': lambda x: x['items'][0].update(posted=d(-400), reviews=[dict(r, date=d(-410)) for r in x['items'][0]['reviews']]),
    'a finding with nothing removed': lambda x: x['items'][0]['rechecks'].append({'date': d(-5), 'by': 'Jordan Ellery', 'result': 'found'}),
}


def run(data):
    path = os.path.join(TMP, 'public-content.yaml')
    yaml.safe_dump(data, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)


try:
    for name, data in (('the committed register', copy.deepcopy(BASE)), ('the posted sample', posted(copy.deepcopy(BASE)))):
        r = run(data)
        if r.returncode:
            sys.exit(f'{name} failed the check:\n{r.stdout}')
        print(f'accepted: {name}')
    failed = []
    for name, fn in CASES.items():
        x = posted(copy.deepcopy(BASE))
        fn(x)
        r = run(x)
        failed += [name] if r.returncode == 0 else []
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    if failed:
        sys.exit(f'{len(failed)} broken registers passed the check')
    print(f'{len(CASES)} broken registers rejected')
finally:
    shutil.rmtree(TMP, ignore_errors=True)
