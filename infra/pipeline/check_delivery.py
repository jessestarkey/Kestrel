"""Check KESTREL's rollback, progressive delivery, and feature flag rules. AP-4.6.1 to
AP-4.6.3, under ASP Section 5.

The rules:
  (1) Rollback. The bundle template's rollback job runs on the protected release runner
      for one chosen tag, verifies the target bundle and image as a deployment does, runs
      rollback_gate.py before it applies anything, and applies the bundle as one set. The
      registry keeps at least one certified release before the fielded one.
  (2) Progressive delivery. The steps widen strictly to 100 percent, every step short of
      it bakes, and a thin window is judged on a stated minimum of requests. The criteria
      name authentication failures and authorization denials as security signals, each
      compared with the fielded release, and the progressive job runs progressive.py
      after verifying its bundle.
  (3) Feature flags. The categories cover every behavior the design names, a flag lives
      at most 180 days, the release gate template runs the flag check, the release risk
      model names it as a gate job, and the Security Team owns every project's flag file.

Run from the repository root: python infra/pipeline/check_delivery.py
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DESIGN_CATEGORIES = {'authorization', 'validation', 'cryptography', 'logging', 'rate-limits', 'diagnostics'}


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


def context():
    return {
        'bundle': read('infra', 'pipeline', 'templates', 'bundle-integrity.gitlab-ci.yml'),
        'gate': read('infra', 'pipeline', 'templates', 'release-gate.gitlab-ci.yml'),
        'codeowners': read('infra', 'gitlab', 'CODEOWNERS'),
        'model': yaml.safe_load(read('infra', 'policy', 'release-risk', 'model.yaml')),
        'retention': yaml.safe_load(read('infra', 'artifactory', 'repositories.yaml'))['retention'],
    }


def job(text, name):
    """One hidden job's block from a template."""
    m = re.search(rf'^{re.escape(name)}:\n((?:[ #].*\n|\n)*)', text + '\n', re.M)
    return m.group(1) if m else ''


def check(progressive, flags, ctx):
    errors = []
    # (1) Rollback.
    rb = job(ctx['bundle'], '.rollback')
    if not rb:
        errors.append('bundle template: has no .rollback job')
    else:
        for need, why in [('tags: [release]', 'run on the protected release runner'), ('$ROLLBACK_TO', 'name the one release to return to'),
                          ('allow_failure: false', 'never be allowed to fail'), ('cosign verify-blob', 'verify the target bundle\'s signature'),
                          ('bundle_manifest.py verify release-manifest.json "$BUNDLE_DIR" --tag "$ROLLBACK_TO"', 'verify every member for the target tag'),
                          ('cosign verify --key "$RELEASE_SIGNING_PUBLIC_KEY"', 'verify the image\'s release signature'),
                          ('--type slsaprovenance1', 'verify the provenance attestation'), ('--type cyclonedx', 'verify the SBOM attestation'),
                          ('rollback_gate.py', 'run the rollback gate')]:
            if need not in rb:
                errors.append(f'rollback job: must {why}')
        apply_at = rb.find('kubectl')
        if apply_at == -1 or apply_at < rb.find('rollback_gate.py') or 'apply -f "$BUNDLE_DIR/k8s"' not in rb:
            errors.append('rollback job: must apply the whole target bundle, and only after the rollback gate')
    if ctx['retention'].get('rollback_depth', 0) < 1:
        errors.append('registry: must keep at least one certified release before the fielded one')
    # (2) Progressive delivery.
    weights = [s['weight'] for s in progressive['steps']]
    if weights != sorted(set(weights)) or weights[-1] != 100 or weights[0] <= 0:
        errors.append('progressive: steps must widen strictly, from a share of traffic to 100 percent')
    if any(s['bake_minutes'] <= 0 for s in progressive['steps'][:-1]):
        errors.append('progressive: every step short of full traffic must bake')
    if progressive.get('minimum_requests', 0) < 1 or progressive.get('thin_windows_allowed', -1) < 0:
        errors.append('progressive: a step needs a minimum of canary requests to be judged')
    crit = {c['id']: c for c in progressive['criteria']}
    for need in ('authentication-failures', 'authorization-denials'):
        c = crit.get(need)
        if not c or c.get('kind') != 'security' or not (c.get('count') or (c.get('floor', 0) > 0 and c.get('ratio', 0) >= 1)):
            errors.append(f'progressive: {need} must be a security criterion compared with the fielded release')
    pd = job(ctx['bundle'], '.progressive-deploy')
    if 'progressive.py' not in pd or '!reference [.verify-bundle, script]' not in pd:
        errors.append('progressive job: must verify its bundle and then run progressive.py')
    # (3) Feature flags.
    for c in sorted(DESIGN_CATEGORIES - set(flags['categories'])):
        errors.append(f'feature flags: the design names {c} as security relevant, and the rules leave it out')
    if not 0 < flags['max_days'] <= 180:
        errors.append('feature flags: a flag may live at most 180 days')
    if set(flags['mechanisms']) != {'release-config', 'gitlab'}:
        errors.append('feature flags: the mechanisms are release-config and gitlab')
    if 'feature_flags.py' not in job(ctx['gate'], '.feature-flag-gate'):
        errors.append('release gate template: the feature-flag-gate job must run feature_flags.py')
    if 'feature-flag-gate' not in ctx['model']['disqualifying']['gate_jobs']:
        errors.append('release risk model: the feature flag check must be a gate job')
    sec = ctx['codeowners'].split('[Security Team review]', 1)[-1].split('\n[', 1)[0]
    if f"/{flags['file']}" not in sec.split('\n'):
        errors.append('CODEOWNERS: the Security Team must review every project\'s feature flag file')
    return errors


def main():
    progressive = yaml.safe_load(open(os.path.join(HERE, 'progressive.yaml'), encoding='utf-8'))
    flags = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'gitlab', 'feature-flags.yaml'), encoding='utf-8'))
    errors = check(progressive, flags, context())
    if errors:
        print('\n'.join(errors))
        return 1
    print(f"rollback verified and gated before it applies, {len(progressive['steps'])} progressive steps judged on "
          f"{len(progressive['criteria'])} criteria, and {len(flags['categories'])} security-relevant flag categories shipped only as release configuration")
    return 0


if __name__ == '__main__':
    sys.exit(main())
