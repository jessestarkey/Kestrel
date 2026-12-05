package provenance_test

import rego.v1

import data.provenance

builders := {"host": "https://gitlab.kestrel.mil/", "runners": {"platform": 101, "mt1": 104}}

expected := {"source": "https://gitlab.kestrel.mil/mt1/analyst-portal", "commit": "0a1b2c3d4e5f60718293a4b5c6d7e8f901234567"}

good := {
	"_type": "https://in-toto.io/Statement/v0.1",
	"predicateType": "https://slsa.dev/provenance/v1",
	"predicate": {
		"buildDefinition": {
			"buildType": "https://gitlab.com/gitlab-org/gitlab-runner/-/blob/v17.11.0/PROVENANCE.md",
			"externalParameters": {"source": "https://gitlab.kestrel.mil/mt1/analyst-portal", "entryPoint": "build-image"},
			"resolvedDependencies": [{"uri": "https://gitlab.kestrel.mil/mt1/analyst-portal", "digest": {"sha256": "0a1b2c3d4e5f60718293a4b5c6d7e8f901234567"}}],
		},
		"runDetails": {"builder": {"id": "https://gitlab.kestrel.mil/groups/mt1/-/runners/104"}},
	},
}

test_a_kestrel_build_passes if {
	count(provenance.deny) == 0 with input as good with data.builders as builders with data.expected as expected
}

test_an_unknown_builder_is_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicate/runDetails/builder/id", "value": "https://gitlab.kestrel.mil/groups/mt1/-/runners/999"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_a_builder_on_another_host_is_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicate/runDetails/builder/id", "value": "https://gitlab.example.com/groups/mt1/-/runners/104"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_another_commit_is_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicate/buildDefinition/resolvedDependencies/0/digest/sha256", "value": "ffff"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_another_project_is_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicate/buildDefinition/externalParameters/source", "value": "https://gitlab.kestrel.mil/mt2/other"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_a_step_written_statement_is_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicate/buildDefinition/buildType", "value": "https://example.com/my-script"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_missing_source_revision_is_refused if {
	bad := json.patch(good, [{"op": "remove", "path": "/predicate/buildDefinition/resolvedDependencies"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}

test_other_provenance_versions_are_refused if {
	bad := json.patch(good, [{"op": "replace", "path": "/predicateType", "value": "https://slsa.dev/provenance/v0.2"}])
	count(provenance.deny) > 0 with input as bad with data.builders as builders with data.expected as expected
}
