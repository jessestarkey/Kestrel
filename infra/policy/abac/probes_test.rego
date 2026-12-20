# The promotion probes, held to the policy. DA-1.2.2.
#
# infra/access/promote.py sends each probe in data.probes to a deployed decision service
# before a policy bundle is promoted, and compares its answer with the expected one. This
# test proves the expected answers are the ones the policy itself gives, so the probes
# cannot drift from the policy they check. Deny probes come first.
package kestrel.probes_test

import rego.v1

import data.kestrel.data_access

test_every_probe_expects_what_the_policy_answers if {
	every p in data.probes {
		got := data_access.allow with input as p.input
		got == p.allow
	}
}

test_deny_probes_come_before_allow_probes if {
	first_allow := min({i | some i, p in data.probes; p.allow})
	every i, p in data.probes {
		after := i >= first_allow
		p.allow == after
	}
}
