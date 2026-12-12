"""Validate an applied change against Azure Policy. DI-2.2.4, under CMP Section 2.

templates/landing-zone.gitlab-ci.yml runs this in the apply job, right after the
reviewed plan is applied. A Tier 0 administrator runs it the same way after a
workstation apply. It:
  (1) Reads the applied plan and lists the resource groups of every resource the plan
      created, changed, or replaced. Deleted resources are left out, since nothing is
      left to evaluate.
  (2) Asks Azure Policy for a fresh compliance scan of each group, and waits for it.
  (3) Summarizes each group's compliance, and fails if any resource is non-compliant.
The result is written to post-change.json, which the change record cites when it
closes. The summary's field names are the policy insights API's, confirmed against the
first scan.

Run in the apply job, after apply:
  tofu show -json plan.tfplan > /tmp/plan.json
  python3 post_change_scan.py /tmp/plan.json
"""
import json, re, subprocess, sys

RG = re.compile(r'/resourceGroups/([^/]+)', re.I)


def groups(plan):
    """Rule (1): the resource groups the plan touched, other than by deleting."""
    out = set()
    for rc in plan.get('resource_changes', []):
        actions = rc.get('change', {}).get('actions', [])
        if actions in (['no-op'], ['read'], ['delete']):
            continue
        after = rc.get('change', {}).get('after') or {}
        if rc.get('type') == 'azurerm_resource_group' and after.get('name'):
            out.add(after['name'])
        elif after.get('resource_group_name'):
            out.add(after['resource_group_name'])
        else:
            m = RG.search(str(after.get('id') or after.get('scope') or after.get('parent_id') or ''))
            if m:
                out.add(m.group(1))
    return sorted(out)


def az(*args):
    return subprocess.run(['az', *args, '--output', 'json'], check=True, capture_output=True, text=True).stdout


def scan(rgs, run=az):
    """Rules (2) and (3). Returns each group's non-compliant count and the errors."""
    result, errors = {}, []
    for rg in rgs:
        run('policy', 'state', 'trigger-scan', '--resource-group', rg)
        summary = json.loads(run('policy', 'state', 'summarize', '--resource-group', rg) or '{}')
        n = (summary.get('results') or {}).get('nonCompliantResources', 0)
        result[rg] = n
        if n:
            errors.append(f'{rg} has {n} non-compliant resources after the change')
    return result, errors


if __name__ == '__main__':
    rgs = groups(json.load(open(sys.argv[1], encoding='utf-8')))
    result, errors = scan(rgs)
    json.dump({'resource_groups': result, 'compliant': not errors}, open('post-change.json', 'w', encoding='utf-8'), indent=1)
    if errors:
        print('Post-change validation failed:\n  ' + '\n  '.join(errors))
        sys.exit(1)
    print(f"Post-change validation passed for {len(rgs)} resource groups: {', '.join(rgs) or 'none touched'}")
