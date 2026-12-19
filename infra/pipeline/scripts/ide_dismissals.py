"""Check a project's IDE finding dismissals, and report the rules developers dismiss most. AP-2.1.3.

A developer who dismisses an inline finding from SonarQube for IDE, rather than fixing
it, records it in the project's .kestrel/ide-dismissals.yaml in the same merge request.
Each entry names the rule, the file, the disposition, the reason, the developer, and the
date. A finding cleared with no entry leaves no trace, so the plugin's ruleset cannot
learn from it.

  check   runs in every merge request pipeline that changes the record, through the
          ide-dismissals job in sast.gitlab-ci.yml, and fails on an incomplete entry.
  report  runs each quarter for the Security Team's SAST baseline review. It reads every
          project's record and lists each rule that at least the threshold number of
          developers dismissed in the quarter.

The workflow stops at disposition. A significant finding the developer dismissed
resurfaces in the gated SAST scan, which the ASP's threshold governs.

Run:  python3 ide_dismissals.py check .kestrel/ide-dismissals.yaml
      python3 ide_dismissals.py report <quarter start> <quarter end> <record>...
"""
import datetime as dt, re, sys
import yaml

# The dismissals and the tuning threshold infra/endpoint/ide/plugins.yaml sets, which
# infra/endpoint/check_ide.py holds these to. The script travels in the pipeline
# templates repository without the register, so it carries its own copy.
DISMISSALS = ('false-positive', 'not-applicable')
THRESHOLD = 3
RULE = re.compile(r'^[a-z][a-z0-9+]*:S\d+$')   # Sonar rule keys, such as python:S5332


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def entry_errors(e):
    errs = []
    where = f"{e.get('rule')} in {e.get('file')}"
    if not RULE.match(str(e.get('rule'))):
        errs.append(f'{where}: the rule is not a SonarQube for IDE rule key, such as python:S5332')
    if not e.get('file'):
        errs.append(f'{where}: names no file')
    if e.get('disposition') not in DISMISSALS:
        errs.append(f"{where}: a dismissal is false-positive or not-applicable, not {e.get('disposition')}")
    if len(str(e.get('reason') or '').split()) < 5:
        errs.append(f'{where}: the reason must say why, in a sentence')
    if not e.get('by'):
        errs.append(f'{where}: names no developer')
    try:
        day(e.get('date'))
    except (TypeError, ValueError):
        errs.append(f'{where}: has no date')
    return errs


def check(record):
    data = yaml.safe_load(open(record, encoding='utf-8')) or {}
    return [x for e in data.get('dismissals') or [] for x in entry_errors(e)]


def report(start, end, records, threshold=THRESHOLD):
    """{rule: [developers]} for each rule dismissed by at least threshold developers in the window."""
    who = {}
    for path in records:
        data = yaml.safe_load(open(path, encoding='utf-8')) or {}
        for e in data.get('dismissals') or []:
            if start <= day(e['date']) <= end:
                who.setdefault(e['rule'], set()).add(e['by'])
    return {r: sorted(devs) for r, devs in sorted(who.items()) if len(devs) >= threshold}


def main():
    if sys.argv[1] == 'check':
        errs = check(sys.argv[2])
        print('\n'.join(errs) or 'every dismissal names its rule, file, disposition, reason, developer, and date')
        sys.exit(1 if errs else 0)
    start, end = day(sys.argv[2]), day(sys.argv[3])
    hot = report(start, end, sys.argv[4:])
    print(f'# IDE rules dismissed by {THRESHOLD} or more developers, {start} to {end}\n')
    for rule, devs in hot.items():
        print(f'- {rule}: {len(devs)} developers. Review it for the SAST baseline.')
    if not hot:
        print('No rule reached the threshold.')


if __name__ == '__main__':
    main()
