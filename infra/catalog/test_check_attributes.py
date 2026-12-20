"""Prove check_attributes.py rejects a schema, policy, test suite, or DMP that breaks one
of its rules. DA-1.2.1 and DA-1.2.4.

Each case edits a copy of one file and runs the check against the copies.
Run from the repository root: python infra/catalog/test_check_attributes.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'attributes.yaml': os.path.join(HERE, 'attributes.yaml'),
       'abac/data_access.rego': os.path.join(ROOT, 'infra', 'policy', 'abac', 'data_access.rego'),
       'abac/data_access_test.rego': os.path.join(ROOT, 'infra', 'policy', 'abac', 'data_access_test.rego'),
       'abac/schema/data.json': os.path.join(ROOT, 'infra', 'policy', 'abac', 'schema', 'data.json'),
       'dmp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')}
CASES = {
    'a version its change log does not record': ('attributes.yaml', 'version: 1.1.0\n', 'version: 1.2.0\n'),
    'an attribute with no source': ('attributes.yaml', '    source: The partner sponsorship record, for a partner client only\n', ''),
    'a feed field the feeds do not send': ('attributes.yaml', '    feed_field: citizenship\n', '    feed_field: nationality\n'),
    'a resource attribute reading a missing label': ('attributes.yaml', '    label: kestrel-vendor\n', '    label: kestrel-payload\n'),
    'a label no attribute reads': ('attributes.yaml', '  provenance:\n    title: Provenance\n    label: kestrel-provenance\n', ''),
    'a schema value the rendered policy copy lacks': ('attributes.yaml', 'values: [analyst, operator, engineer, administrator, auditor]', 'values: [analyst, operator, engineer, administrator, auditor, reviewer]'),
    'a policy reading an attribute outside the schema': ('abac/data_access.rego', 'object.get(subject, "vendor_rights", [])', 'object.get(subject, "clearance", [])'),
    'no deny case for NOFORN': ('abac/data_access_test.rego', 'test_deny_noforn_to_a_foreign_national', 'test_refuse_foreign_national'),
    'no deny case for Vendor B': ('abac/data_access_test.rego', 'test_deny_vendor_b_data_without_vendor_b_rights', 'test_deny_second_vendor'),
    'a deny case after an allow case': ('abac/data_access_test.rego', 'test_allow_any_team_reads_a_finished_report', 'test_deny_late_case'),
    'a DMP without the citizenship attribute': ('dmp.md', '| Citizenship | An ISO 3166-1 alpha-3 country code |', '| Nationality | An ISO 3166-1 alpha-3 country code |'),
    'a DMP stating no schema version': ('dmp.md', 'at version 1.1.0,', 'at its current version,'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        for k, src in SRC.items():
            os.makedirs(os.path.dirname(os.path.join(tmp, k)), exist_ok=True)
            shutil.copy(src, os.path.join(tmp, k))
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_attributes.py'), os.path.join(tmp, 'attributes.yaml'),
                            os.path.join(tmp, 'abac'), os.path.join(tmp, 'dmp.md')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken schemas or policies passed the check')
print(f'{len(CASES)} broken schemas and policies rejected')
