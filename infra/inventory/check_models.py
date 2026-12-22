"""Check the model records' enrichment and certified versions. AI-6.7.1 and AI-6.7.2.

check_applications.py holds every record's shared fields. This check adds what a model
record carries beyond them, in five rules:
  (1) Every model record names its accountable owner as a person, never a team, and both
      classifications: the training corpus's and the inference inputs', from the tag
      taxonomy. A corpus may be publisher-held only for a third-party model.
  (2) Its publisher is an approved Approved AI Component Catalog model entry whose
      used_by names the model, so the value resolves to the catalog, not a restatement.
  (3) Its enrichment carries a date, no later than the clock, or the placeholder a
      pending change holds.
  (4) Every certified version passes the same rules the certification gate applies when
      it registers one (register_model.py), its versions and artifacts are unique, and it
      was registered no later than the clock. A record with a version is fielded or retired, and a
      third-party record's certified list is exactly the use cases its versions carry.
  (5) The certification gate's registration job runs register_model.py on the release
      runner, and the Assets schema lists every model attribute this check reads.

Run from the repository root: python infra/inventory/check_models.py [path-to-register]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import register_model  # noqa: E402

ENRICHMENT = list(register_model.ENRICHMENT) + ['enriched']
PERSON = re.compile(r"^[A-Z][a-z'-]+(?: [A-Z][a-z'-]+)+, .+$")


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def check(reg, clock):
    errors = []
    tags = load('infra', 'inventory', 'tagging.yaml')['tags']
    teams = set(tags['owner-team']['allowed'])
    classes = set(tags['classification']['allowed'])
    catalog = {e['id']: e for e in load('tools', 'ai', 'catalog.yaml')['entries']}
    for mid, r in (reg.get('models') or {}).items():
        # (1)
        owner = str(r.get('accountable_owner') or '')
        if not PERSON.match(owner) or owner.split(',')[0] in teams or 'Team' == owner.split(',')[0].split()[-1]:
            errors.append(f'{mid}: accountable_owner must name a person and their role, not a team')
        if r.get('classification_inference') not in classes:
            errors.append(f"{mid}: classification_inference must be one of {sorted(classes)}")
        corpus = r.get('classification_corpus')
        if corpus not in classes and not (corpus == 'publisher-held' and r.get('origin') == 'third-party'):
            errors.append(f'{mid}: classification_corpus must be a tag value, or publisher-held for a third-party model')
        # (2)
        e = catalog.get(r.get('publisher'))
        if not e or e.get('category') != 'model' or e.get('status') != 'approved' or mid not in (e.get('used_by') or []):
            errors.append(f"{mid}: publisher {r.get('publisher')} must be an approved catalog model entry that names it in used_by")
        # (3)
        when = str(r.get('enriched', ''))
        if when != 'DATE-PENDING':
            try:
                if dt.date.fromisoformat(when) > clock:
                    errors.append(f'{mid}: enriched after the clock')
            except ValueError:
                errors.append(f'{mid}: enriched must be a date')
        # (4)
        versions = r.get('versions')
        if not isinstance(versions, list):
            errors.append(f'{mid}: versions must be a list, empty until a version is certified')
            continue
        seen = []
        for v in versions:
            prior = dict(r, versions=seen, lifecycle='fielded')
            cert = dict(v, acceptance_passed=v.get('use_cases'))
            try:
                register_model.decide(prior, cert, clock)
            except ValueError as ex:
                errors.append(f"{mid} {v.get('version')}: {ex}")
            if v.get('artifact') in [x.get('artifact') for x in seen]:
                errors.append(f"{mid} {v.get('version')}: the same artifact is registered twice")
            try:
                if dt.date.fromisoformat(str(v.get('registered'))) > clock:
                    errors.append(f"{mid} {v.get('version')}: registered after the clock")
            except ValueError:
                errors.append(f"{mid} {v.get('version')}: registered must be a date")
            seen.append(v)
        if versions and r.get('lifecycle') not in ('fielded', 'retired'):
            errors.append(f'{mid}: has a certified version, so it must be fielded or retired')
        if r.get('origin') == 'third-party':
            got = sorted({u for v in versions for u in v.get('use_cases') or []})
            if sorted(r.get('certified') or []) != got:
                errors.append(f'{mid}: certified must list exactly the use cases its versions carry, {got}')
    # (5)
    tpl = open(os.path.join(ROOT, 'infra', 'pipeline', 'templates', 'inventory-registration.gitlab-ci.yml'), encoding='utf-8').read()
    job = tpl.split('.register-model:', 1)[1] if '.register-model:' in tpl else ''
    if 'register_model.py "$ASSETS_KEY"' not in job or 'tags: [release]' not in job:
        errors.append('inventory-registration template: .register-model must run register_model.py on the release runner')
    schema = load('infra', 'inventory', 'assets-schema.yaml')
    missing = set(ENRICHMENT + ['versions']) - set(schema.get('model_attributes') or [])
    if missing:
        errors.append(f"assets-schema.yaml: model_attributes lacks {', '.join(sorted(missing))}")
    return errors


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'applications.yaml')
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = check(reg, clock)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    models = reg.get('models') or {}
    print(f"{len(models)} model records enriched, with {sum(len(m['versions']) for m in models.values())} certified versions registered")
