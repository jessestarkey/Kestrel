"""Create the board issue for each cycle of a periodic control.

A periodic activity, such as an annual review, is Done once its procedure is in place
and its first cycle is scheduled. Each cycle is then its own small issue, a sub-issue
of the activity, which closes when that cycle's record is filed. CYCLES below lists
every cycle due so far, and a run creates the ones the board lacks.

Usage (from the kestrel repo root):
    python tools/github/recurring.py                                   create the cycles due so far
    python tools/github/recurring.py close KEY@CYCLE --as-of DATE      close a cycle with its record

A cycle is closed only once its record is filed at evidence/<key>/<cycle>.md, and
tools/github/pace.py --check fails while any cycle is past due without one.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issues as I

WIKI = 'https://github.com/jessestarkey/Kestrel/wiki'
CYCLES = {
    'GV-1.2.3': {
        'title': 'Roles and responsibilities review',
        'outcome': 'GV-1.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Governance-Program-Charter#2-governance-roles-responsibilities-and-appointments',
        'scope': ('Review the role definitions in the Governance Program Charter and the responsibility matrix in the SSP. '
                  'Look for activities that fell between positions, and correct any assignment that no longer matches '
                  'how the program operates. A gap that reassignment cannot close goes to the risk register.'),
        'triggers': 'any change of role holder, organization, contract, or boundary',
        'due': [('2028', '2028-01-15', '2028-02-15'), ('2029', '2029-01-15', '2029-02-15')],
    },
    'AP-2.22.2': {
        'title': 'Build infrastructure access review',
        'outcome': 'AP-2.22',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Account-Management-Plan#6-access-review',
        'scope': ('Review the vault grants and Azure roles of each pipeline identity in infra/identity/workloads.yaml, each '
                  'GitLab runner scope and protection in infra/pipeline/runners.yaml, and who may approve the '
                  'protected release runner. Remove anything a pipeline no longer uses, and record the review.'),
        'triggers': 'a new team, runner, or release target, or a change to Certification to Field',
        'due': [('2028-H1', '2028-03-27', '2028-04-27'), ('2028-H2', '2028-09-27', '2028-10-27')],
    },
    'GV-5.9.2': {
        'title': 'SCTM review and validation against the SSP',
        'outcome': 'GV-5.9',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md#review-and-update',
        'scope': ('Compare every SCTM row with the SSP by hand, beyond what the workflow check compares: whether each '
                  'narrative still matches what was built, and whether each provider still offers what the row inherits. '
                  'Fix any disagreement in its source, and record the review.'),
        'triggers': 'an AO retailoring, a categorization change, or a provider changing its responsibility matrix',
        'due': [('2028-H1', '2028-03-31', '2028-04-30'), ('2028-H2', '2028-09-30', '2028-10-31')],
    },
    'DA-3.2.1': {
        'title': 'Cryptographic inventory annual review',
        'outcome': 'DA-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Key-Management-Plan#1-tls-and-algorithm-baselines',
        'scope': ('Review every entry in infra/crypto/inventory.yaml against what is deployed and what vendors now '
                  'support, move any entry whose product gained CNSA 2.0 support, close or re-date each mitigation, '
                  'and record the review.'),
        'triggers': 'a new cryptographic use, a vendor shipping post-quantum support, or new NSA guidance',
        'due': [('2028', '2028-10-03', '2028-11-03')],
    },
    'RK-1.1.3': {
        'title': 'Risk assessment methodology annual review',
        'outcome': 'RK-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter#1-risk-assessment-methodology',
        'scope': ('Read the distribution of scores in the risk register and any score the AO or the steering committee '
                  'overturned, recalibrate the scales if ratings cluster at one end, and update every plan that uses '
                  'the units in the same cycle.'),
        'triggers': 'ratings clustering at one end, an overturned score, or a shift in the mission, categorization, or threat picture',
        'due': [('2028', '2028-10-18', '2028-11-18')],
    },
    'AP-2.3.2': {
        'title': 'SAST false-positive baseline quarterly review',
        'outcome': 'AP-2.3',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/sast/baseline.yaml',
        'scope': ('Review every rule disabled in infra/gitlab/sast-ruleset.toml and every finding dismissed as a false '
                  'positive in the quarter, re-enable any whose reason no longer holds, and set the next review date '
                  'for each entry.'),
        'triggers': 'an update to the rule content of the analyzers, or a confirmed flaw a suppression had hidden',
        'due': [('2028-Q1', '2028-02-02', '2028-02-16'), ('2028-Q2', '2028-05-02', '2028-05-16'), ('2028-Q3', '2028-08-02', '2028-08-16'),
                ('2028-Q4', '2028-11-02', '2028-11-16')],
    },
    'AP-2.8.2': {
        'title': 'License acceptance policy annual review',
        'outcome': 'AP-2.8',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Application-Security-Plan#3-secure-coding-and-dependency-standards',
        'scope': ('Review the accepted, counsel-reviewed, and refused licenses in infra/policy/dependencies/criteria.yaml with '
                  'program counsel, settle any license reviewers met this year that the policy does not name, and update '
                  'the ASP and the Xray license policy together.'),
        'triggers': 'a new license family in a proposed dependency, or a change in how program counsel views one',
        'due': [('2028', '2028-10-15', '2028-11-15')],
    },
    'AP-2.8.3': {
        'title': 'Component provenance criteria semi-annual review',
        'outcome': 'AP-2.8',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Application-Security-Plan#3-secure-coding-and-dependency-standards',
        'scope': ('Review each provenance threshold in infra/policy/dependencies/criteria.yaml against the exceptions granted '
                  'and the components refused since the last review, and adjust a threshold where the evidence shows it '
                  'is too loose or too tight.'),
        'triggers': 'a supply chain attack through an accepted component, or a run of exceptions against one criterion',
        'due': [('2028-H1', '2028-04-15', '2028-05-15'), ('2028-H2', '2028-10-15', '2028-11-15')],
    },
    'AP-6.1.3': {
        'title': 'Application Security Plan annual review',
        'outcome': 'AP-6.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Application-Security-Plan#periodic-review-and-revision',
        'scope': ('Review the Application Security Plan against the pipeline, the coding standard, the approved '
                  'component catalog, the release thresholds, and the application threat landscape, and revise anything '
                  'that no longer matches. A revision goes back to the Configuration Control Board for approval.'),
        'triggers': ('a change to the coding standard, a release threshold, or the component catalog, a new kind of '
                     'application, or a change to a governing requirement'),
        'due': [('2028', '2028-10-06', '2028-11-06'), ('2029', '2029-06-17', '2029-07-17')],
    },
    'CO-2.1.2': {
        'title': 'Continuous Monitoring Plan annual review',
        'outcome': 'CO-2.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Continuous-Monitoring-Plan#periodic-review-and-revision',
        'scope': ('Review every metric, frequency, and reporting cadence against what monitoring actually produced, '
                  'and against the current SIP, CCSD, and SCTM. Return any change to the AO for approval.'),
        'triggers': 'a trend analysis proposal, a missed metric found another way, an AO retailoring, or a significant change',
        'due': [('2028', '2028-10-27', '2028-11-27'), ('2029', '2029-05-31', '2029-06-30')],
    },
    'DI-7.1.3': {
        'title': 'VPMP annual review',
        'outcome': 'DI-7.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Vulnerability-and-Patch-Management-Plan#periodic-review-and-revision',
        'scope': ('Review each deadline against the year\'s findings and exceptions, since a severity routinely met by '
                  'exception signals an unrealistic deadline. Recheck the plan against the threat environment, the risk '
                  'charter, and the scanning and patching tools, and return any change to the Configuration Control Board.'),
        'triggers': 'a campaign against a product KESTREL runs, a risk charter change, a tool change, or a change to CCSD tailoring action 3',
        'due': [('2028', '2028-10-29', '2028-11-29')],
    },
    'GV-5.1.3': {
        'title': 'SADD annual review',
        'outcome': 'GV-5.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/docs/03-sadd/index.md#10-approval-and-periodic-review',
        'scope': ('Review the SADD against the fielded architecture, the approved CCSD, the system description, and the '
                  'SABER version, and revise anything that no longer matches. A revision that changes the design goes '
                  'back to the AO for approval.'),
        'triggers': ('a CCSD revision that changes the approved control set, an overlay applied or removed, a '
                     'categorization change, or the fielded architecture diverging from the SADD'),
        'due': [('2028', '2028-09-16', '2028-10-16')],
    },
    'ID-5.1.3': {
        'title': 'Account Management Plan annual review',
        'outcome': 'ID-5.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Account-Management-Plan#periodic-review-and-revision',
        'scope': ('Review the Account Management Plan against the identity platform as it runs, the account management '
                  'procedures, and the governing requirements, and revise anything that no longer matches. A revision '
                  'goes back to the Configuration Control Board for approval.'),
        'triggers': ('a change to the identity platform, a new identity population such as a new partner nation, '
                     'or a change to a governing requirement'),
        'due': [('2028', '2028-02-10', '2028-03-10'), ('2029', '2029-02-10', '2029-03-10')],
    },
    'DA-3.3.2': {
        'title': 'Vault service tier review',
        'outcome': 'DA-3.3',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Management-Plan#2-key-ownership-and-vault-infrastructure-and-vault-infrastructure',
        'scope': ('Review the vault tiers in KMP Section 2 against the required FIPS 140-3 validation level, hardware '
                  'protection, availability, and the year\'s throttling record in Splunk. Record the result, and send any '
                  'change of tier to the Configuration Control Board.'),
        'triggers': ('a change to the provider\'s Key Vault tiers or their validation, sustained throttling, or a new '
                     'workload whose key traffic the current tier cannot carry'),
        'due': [('2028', '2028-03-14', '2028-04-14'), ('2029', '2029-03-14', '2029-04-14')],
    },
    'GV-5.6.3': {
        'title': 'Interconnection agreement review',
        'outcome': 'GV-5.6',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Interconnection-Agreement-Register',
        'scope': ('Revalidate each agreement with its counterpart, including the downstream systems its information '
                  'reaches. Renew, revise, or end it, record the new review date in agreements.yaml, and regenerate the '
                  'register page. An agreement that is not renewed has its firewall rules removed before it lapses.'),
        'triggers': ('a change to either party\'s categorization, controls, or authorization, a new or retired flow '
                     'across the boundary, or a counterpart reporting a compromise'),
        'due': [('2028', '2028-11-30', '2028-12-30')],
    },
    'GV-3.1.2': {
        'title': 'Supplier register review',
        'outcome': 'GV-3.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Supplier-Register',
        'scope': ('Confirm each supplier\'s reach and tier still match what it can reach, that every Tier 1 supplier was '
                  'reassessed within the year and every other supplier within three, and that every open finding has a '
                  'current owner and date. Record the results in suppliers.yaml and regenerate the register page.'),
        'triggers': ('a supplier acquisition or ownership change, a public compromise of a supplier, a new contract in '
                     'the Security Implementation Plan, or a supplier gaining reach into the fleet, mission data, or keys'),
        'due': [('2028', '2028-12-01', '2028-12-31')],
    },
    'GV-5.12.3': {
        'title': 'Provider authorization status check',
        'outcome': 'GV-5.12',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Provider-Authorization-Register',
        'scope': ('Confirm each provider\'s authorization is still current, record the date in providers.yaml, and '
                  'regenerate the register page. Integrate any new customer responsibility matrix into the SCTM, and '
                  'chase each open provider item before its needed-by date.'),
        'triggers': ('a provider changing its authorization, scope, or responsibility matrix, or a new service '
                     'KESTREL would inherit from'),
        'due': [('2027-Q4', '2027-09-15', '2027-10-07'), ('2028-Q1', '2027-12-15', '2028-01-07'), ('2028-Q2', '2028-03-15', '2028-04-07'),
                ('2028-Q3', '2028-06-15', '2028-07-07'), ('2028-Q4', '2028-09-15', '2028-10-07'),
                ('2029-Q1', '2028-12-15', '2029-01-07')],
    },
    'NE-2.2.4': {
        'title': 'Internal connection review',
        'outcome': 'NE-2.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan#10-boundary-and-api-protection',
        'scope': ('With each managed service\'s owner, review every connection the service makes out of its spoke '
                  'against the documented data flows. End any that no longer carries a required flow, record the '
                  'review date and any ended connection in service-integration.yaml, and remove rule base entries '
                  'nothing uses.'),
        'triggers': 'a new managed service, a retired application, or a change to a documented data flow',
        'due': [('2027-Q4', '2027-09-28', '2027-10-20'), ('2028-Q1', '2027-12-28', '2028-01-20'), ('2028-Q2', '2028-03-28', '2028-04-20'),
                ('2028-Q3', '2028-06-28', '2028-07-20'), ('2028-Q4', '2028-09-28', '2028-10-20')],
    },
    'ID-4.6.5': {
        'title': 'Break-glass account test',
        'outcome': 'ID-4.6',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Break-Glass-Account-Retrieval#testing',
        'scope': ('With both custodians, exercise the cloud and directory break-glass sets by a planned use of the '
                  'Break-Glass Account Retrieval runbook. Confirm each Splunk finding and the direct Azure Monitor '
                  'alert arrive, confirm a directory session is logged off at four hours, then rotate and reseal every '
                  'credential used and record the result.'),
        'triggers': 'a change to a break-glass account, its custodians, its consoles, or the identity platform it recovers',
        'due': [('2028-Q1', '2028-01-21', '2028-03-31'), ('2028-Q2', '2028-04-01', '2028-06-30'), ('2028-Q3', '2028-07-01', '2028-09-30'), ('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'RK-1.8.2': {
        'title': 'POA&M milestone review',
        'outcome': 'RK-1.8',
        'conmon': 'Periodic (Monthly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Plan-of-Action-and-Milestones#2-milestone-monitoring-and-reporting',
        'scope': ('Confirm every milestone due this month was met or escalated before its date, record each rebaseline '
                  'with its reason, and mark Delayed any item whose completion moved. Check each condition of the '
                  'interim authorization to test, and escalate to the AO any item whose slip would reach a condition\'s '
                  'due date. Send open items by severity, and the conditions, to the AO in the monthly summary.'),
        'triggers': 'a slip on an item tied to an authorization condition, or a new SAR',
        'due': [('2027-12', '2027-12-24', '2027-12-31'), ('2028-01', '2028-01-24', '2028-01-31'), ('2028-02', '2028-02-22', '2028-02-29'), ('2028-03', '2028-03-24', '2028-03-31'), ('2028-04', '2028-04-23', '2028-04-30'), ('2028-05', '2028-05-24', '2028-05-31'), ('2028-06', '2028-06-23', '2028-06-30'), ('2028-07', '2028-07-24', '2028-07-31'), ('2028-08', '2028-08-24', '2028-08-31'), ('2028-09', '2028-09-23', '2028-09-30'), ('2028-10', '2028-10-24', '2028-10-31'), ('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'GV-4.1.3': {
        'title': 'AI use case inventory review and discovery sweep',
        'outcome': 'GV-4.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter#1-aiml-use-case-inventory-and-risk-tiering',
        'scope': ('Run the Resource Graph query in tools/ai/discovery.kql across every subscription, check the license '
                  'register for AI purchases, and confirm each vendor AI feature in discovery.yaml is still in its recorded '
                  'state. Send anything found through intake or switch it off, record the sweep, and reassess any use case '
                  'whose purpose, data, autonomy, or users changed.'),
        'triggers': 'a new product or contract, a vendor release that adds an AI feature, or a change to a use case',
        'due': [('2028-Q1', '2028-03-15', '2028-03-31'), ('2028-Q2', '2028-06-01', '2028-06-30'), ('2028-Q3', '2028-09-01', '2028-09-30'), ('2028-Q4', '2028-12-01', '2028-12-31')],
    },
    'RS-4.1.3': {
        'title': 'Incident response plan review',
        'outcome': 'RS-4.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Incident-Response-Plan#periodic-review-and-revision',
        'scope': ('Review the IRP against changes to the response team, the reporting obligations, the criticality and '
                  'severity models, the systems it covers, the response runbooks, and the findings of the year\'s incidents and exercises. '
                  'Revise it, route the revision to the Configuration Control Board, and circulate the approved plan.'),
        'triggers': 'a change to the response team, a reporting deadline, the CSSP agreement, or a major incident',
        'due': [('2029', '2029-01-03', '2029-02-03')],
    },
    'GV-1.5.3': {
        'title': 'Board decision log review',
        'outcome': 'GV-1.5',
        'conmon': 'Periodic (Monthly)',
        'team': 'Program Office (chief engineer)',
        'procedure': f'{WIKI}/Configuration-Control-Board-Decision-Log',
        'scope': ('Confirm every change the board coordinated or escalated this month is in the decision log with '
                  'its source and rationale, and that each open condition is still tracked or has been closed by '
                  'a later decision. Report the month\'s decisions to the program manager.'),
        'triggers': 'an escalation to the steering committee or the AO',
        'due': [('2027-08', '2027-08-25', '2027-08-31'), ('2027-09', '2027-09-24', '2027-09-30'), ('2027-10', '2027-10-25', '2027-10-31'), ('2027-11', '2027-11-24', '2027-11-30'), ('2027-12', '2027-12-24', '2027-12-31'), ('2028-01', '2028-01-24', '2028-01-31'), ('2028-02', '2028-02-22', '2028-02-29'), ('2028-03', '2028-03-24', '2028-03-31'), ('2028-04', '2028-04-23', '2028-04-30'), ('2028-05', '2028-05-24', '2028-05-31'), ('2028-06', '2028-06-23', '2028-06-30'), ('2028-07', '2028-07-24', '2028-07-31'), ('2028-08', '2028-08-24', '2028-08-31'), ('2028-09', '2028-09-23', '2028-09-30'), ('2028-10', '2028-10-24', '2028-10-31'), ('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'DI-1.1.5': {
        'title': 'License and usage review',
        'outcome': 'DI-1.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan#1-provisioning-and-secure-defaults',
        'scope': ('Compare each contract\'s measured usage with its licensed quantity and terms, record the review date '
                  'in licenses.yaml, and license or remove any usage outside its terms. Confirm no peer-to-peer file '
                  'sharing software has been found.'),
        'triggers': 'a new product or contract, a true-up date, or a detected peer-to-peer client',
        'due': [('2027-Q4', '2027-10-15', '2027-11-01'), ('2028-Q1', '2028-01-15', '2028-02-01'), ('2028-Q2', '2028-04-15', '2028-05-01'), ('2028-Q3', '2028-07-15', '2028-08-01'), ('2028-Q4', '2028-10-15', '2028-11-01')],
    },
    'AP-2.15.2': {
        'title': 'IaC misconfiguration baseline quarterly review',
        'outcome': 'AP-2.15',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/infra/policy/iac/baseline.yaml',
        'scope': ('Review every IaC scanning rule disabled in the program ruleset, every per-file suppression, and every '
                  'finding dismissed or left open in the quarter. Close or renew each entry, and set its next review date.'),
        'triggers': 'an update to the IaC analyzer rules, or a confirmed misconfiguration a suppression had hidden',
        'due': [('2028-Q2', '2028-06-16', '2028-06-30'), ('2028-Q3', '2028-09-16', '2028-09-30'), ('2028-Q4', '2028-12-16', '2028-12-31')],
    },
    'RC-2.1.1': {
        'title': 'Backup platform access review',
        'outcome': 'RC-2.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/infra/backup/security.yaml',
        'scope': ('Compare the backup console role list, MFA, FIPS mode, and service account with the backup security '
                  'register, and review the members and checkouts of the two backup safes with the ISSO.'),
        'triggers': 'a backup platform upgrade, or a change to either backup safe',
        'due': [('2028-Q2', '2028-06-16', '2028-06-30'), ('2028-Q3', '2028-09-16', '2028-09-30'), ('2028-Q4', '2028-12-16', '2028-12-31')],
    },
    'RC-2.2.2': {
        'title': 'Backup key recovery test',
        'outcome': 'RC-2.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Management-Plan',
        'scope': ('Restore one copy of each backup job at the alternate site using only the alternate site key manager, '
                  'and confirm each job key rotated within the year and every retired key still decrypts its copies.'),
        'triggers': 'a key manager upgrade, or the destruction of any backup key',
        'due': [('2029', '2029-02-01', '2029-03-01')],
    },
    'DA-3.13.3': {
        'title': 'Key management plan review',
        'outcome': 'DA-3.13',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Management-Plan',
        'scope': ('Review the whole KMP against changes to algorithms, key tiers, the separation register, and the '
                  'post-quantum milestones, and against the year of key and certificate events. Route the revision '
                  'to the Configuration Control Board and circulate the approved plan.'),
        'triggers': 'an algorithm or key tier change, a post-quantum milestone, or a key compromise',
        'due': [('2029', '2029-02-01', '2029-03-01')],
    },
    'GV-5.10.2': {
        'title': 'Reauthorization trigger criteria review',
        'outcome': 'GV-5.10',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Ongoing-Authorization',
        'scope': ('Review the trigger criteria with the AO against the year of Security Impact Analysis records and the '
                  'authorization decision, revise any criterion that missed a change, and rerun the trigger check.'),
        'triggers': 'a new authorization decision, or a change the criteria failed to flag',
        'due': [('2029', '2029-01-04', '2029-02-04')],
    },
    'GV-5.10.3': {
        'title': 'Quarterly authorization status report',
        'outcome': 'GV-5.10',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Ongoing-Authorization',
        'scope': ('Draft the report with tools/authorization/status_report.py, add the ISSM determination, send it to '
                  'the AO through eMASS, and mark each Security Impact Analysis record it reports.'),
        'triggers': 'the end of each quarter while the authorization stands',
        'due': [('2028-Q1', '2028-03-17', '2028-03-31'), ('2028-Q2', '2028-06-16', '2028-06-30'), ('2028-Q3', '2028-09-16', '2028-09-30'), ('2028-Q4', '2028-12-16', '2028-12-31')],
    },
    'RK-1.2.3': {
        'title': 'Risk appetite and tolerance review',
        'outcome': 'RK-1.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter',
        'scope': ('Read the year of risk acceptances by tier and band, revise any band that was routinely exceeded, and '
                  'rerun the outcomes that consume the bands. Record the AO approval of any change.'),
        'triggers': 'the annual date, or a band routinely exceeded',
        'due': [('2028', '2028-10-18', '2028-11-18')],
    },
    'AP-2.2.1': {
        'title': 'Secure coding standard review',
        'outcome': 'AP-2.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Application-Security-Plan#3-secure-coding-and-dependency-standards',
        'scope': ('Review infra/policy/coding-standard/standard.yaml and its Semgrep rules against the year of SAST '
                  'findings, new CWE entries, and any language added to the approved list, and route the revision to '
                  'the Configuration Control Board.'),
        'triggers': 'a new approved language, a recurring finding class, or a change to the CWE Top 25',
        'due': [('2029', '2029-02-27', '2029-03-27')],
    },
    'AP-2.16.2': {
        'title': 'Hardening waiver review',
        'outcome': 'AP-2.16',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Application-Security-Plan#3-secure-coding-and-dependency-standards',
        'scope': ('Review each waiver in infra/policy/hardening/waivers.yaml for its compensating control and expiry, '
                  'decide again any waiver expiring before the next review, and close any whose cause is fixed.'),
        'triggers': 'a waiver within 90 days of expiry, or a fix that removes a waiver\'s cause',
        'due': [('2028-Q2', '2028-06-16', '2028-06-30'), ('2028-Q3', '2028-09-16', '2028-09-30'), ('2028-Q4', '2028-12-16', '2028-12-31')],
    },
    'RK-1.4.3': {
        'title': 'Risk acceptance re-review',
        'outcome': 'RK-1.4',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Risk-Acceptance-Process#3-periodic-re-review',
        'scope': ('Re-score each acceptance in tools/risk/acceptances.yaml against the bands in force, send each to its '
                  'deciding authority to keep, extend, or reopen, and record the review date in the register.'),
        'triggers': 'an acceptance within 30 days of expiry, or a change to the tolerance bands',
        'due': [('2028-Q2', '2028-06-13', '2028-06-27'), ('2028-Q3', '2028-09-12', '2028-09-26'), ('2028-Q4', '2028-12-12', '2028-12-26')],
    },
    'GV-5.2.3': {
        'title': 'Security Implementation Plan review',
        'outcome': 'GV-5.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE), with each owning team',
        'procedure': 'https://github.com/jessestarkey/Kestrel/blob/main/docs/04-sip/index.md#periodic-review-and-revision',
        'scope': ('Refresh the record statuses from the board, review each selection against product and contract '
                  'changes, and route any substitution through a Security Impact Analysis before the program manager '
                  'approves the revision.'),
        'triggers': 'a product or contract change, or a record that falls behind the board',
        'due': [('2028-Q2', '2028-06-16', '2028-06-30'), ('2028-Q3', '2028-09-16', '2028-09-30'), ('2028-Q4', '2028-12-16', '2028-12-31')],
    },
    'DA-2.5.1': {
        'title': 'Customer-managed key decision review',
        'outcome': 'DA-2.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Management-Plan#2-key-ownership-and-vault-infrastructure',
        'scope': ('Review the ownership tiers and the services where a customer-managed key does not fit in '
                  'infra/crypto/keys/ownership.yaml against new services and vendor support, and update KMP Section 2.'),
        'triggers': 'a new managed service, or a vendor adding customer-managed key support',
        'due': [('2029', '2029-02-27', '2029-03-27')],
    },
    'DA-2.5.2': {
        'title': 'Key ownership tier mapping review',
        'outcome': 'DA-2.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Management-Plan#2-key-ownership-and-vault-infrastructure',
        'scope': ('Check each CCSD information type\'s tier in infra/crypto/keys/ownership.yaml and each key\'s classes '
                  'in the CMK register, and confirm the platform tier still admits no spoke.'),
        'triggers': 'a CCSD change, or a new data class',
        'due': [('2029', '2029-02-27', '2029-03-27')],
    },
    'ID-1.5.4': {
        'title': 'krbtgt key rotation',
        'outcome': 'ID-1.5',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Account-Management-Plan#3-credential-and-secret-rotation',
        'scope': ('Run rotate-krbtgt.yml, confirm replication before each reset and ten hours between them, and record both resets. Confirm LAPS and the group Managed Service Accounts rotated on their own 30-day schedule.'),
        'triggers': 'a suspected Tier 0 compromise, or a domain controller restored from backup',
        'due': [('2028-H2', '2028-10-09', '2028-11-08')],
    },
    'ID-2.4.5': {
        'title': 'Unauthenticated action inventory annual review',
        'outcome': 'ID-2.4',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Account-Management-Plan#5-role-based-access-control-rbacgbac-model',
        'scope': ('Check every action in the unauthenticated action inventory against what each service exposes without sign-in, and confirm each still has its reason and its protections.'),
        'triggers': 'a new public endpoint, or a service that adds an anonymous feature',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'DI-2.4.1': {
        'title': 'Maintenance procedures annual review',
        'outcome': 'DI-2.4',
        'conmon': 'Periodic (Annual)',
        'team': 'IT Operations',
        'procedure': f'{WIKI}/Configuration-Management-Plan#14-maintenance',
        'scope': ('Review CMP Section 14 against the maintenance records of the past year, and re-approve each tool in infra/maintenance/tools.yaml.'),
        'triggers': 'a new device class, a new maintenance supplier, or a maintenance incident',
        'due': [('2029', '2029-02-28', '2029-03-31')],
    },
    'DI-2.4.3': {
        'title': 'Support agreements and spare parts annual review',
        'outcome': 'DI-2.4',
        'conmon': 'Periodic (Annual)',
        'team': 'IT Operations',
        'procedure': f'{WIKI}/Configuration-Management-Plan#14-maintenance',
        'scope': ('Confirm each support agreement in infra/maintenance/support.yaml is in force, and that its response time and the spares on hand still fit the recovery time objective.'),
        'triggers': 'an agreement lapsing, a supplier change, or a recovery tier change',
        'due': [('2029', '2029-02-28', '2029-03-31')],
    },
    'DA-1.8.1': {
        'title': 'Media marking procedures annual review',
        'outcome': 'DA-1.8',
        'conmon': 'Periodic (Annual)',
        'team': 'Fleet Operations',
        'procedure': f'{WIKI}/Media-Protection-Procedures#1-marking',
        'scope': ('Review the permitted media classes and their labels against the media in custody, and reconcile the custody records.'),
        'triggers': 'a new media class, or a marking error found in an inspection',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'DA-1.9.2': {
        'title': 'Data retention and disposition schedule annual review',
        'outcome': 'DA-1.9',
        'conmon': 'Periodic (Annual)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/Data-Management-Plan#5-retention-minimization-and-encryption-requirements',
        'scope': ('Check each retention period against the cited records schedule items, and confirm the dispositions due in the past year were carried out and recorded.'),
        'triggers': 'a new records schedule from the records officer, or a new data class',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'DA-1.9.3': {
        'title': 'Data minimization requirements annual review',
        'outcome': 'DA-1.9',
        'conmon': 'Periodic (Annual)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/Data-Management-Plan#5-retention-minimization-and-encryption-requirements',
        'scope': ('Confirm each data class collects only the fields its purpose needs, and that the minimization rules still match what the pipelines keep.'),
        'triggers': 'a new collection source, or a change in a data class purpose',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'RS-1.7.1': {
        'title': 'CSSP service agreement annex annual review',
        'outcome': 'RS-1.7',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Incident-Response-Plan#8-cyber-defense-service-provider-coordination',
        'scope': ('With the CSSP, review the annex\'s division of functions, the telemetry it receives, and its reporting and directive terms against IRP Section 8 and tools/cssp/agreement.yaml.'),
        'triggers': 'a change to the boundary, the reporting obligations, or the telemetry KESTREL sends',
        'due': [('2029', '2029-04-19', '2029-05-19')],
    },
    'GV-3.2.1': {
        'title': 'Contract security clause library annual review',
        'outcome': 'GV-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Supply-Chain-Risk-Management-Plan#3-contract-security-requirements',
        'scope': ('Check each regulatory clause against its current text and any class deviation, and retire or add KESTREL clauses as the program\'s needs change.'),
        'triggers': 'a new DFARS or FAR rule, a class deviation, or a new kind of contract',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'GV-3.2.3': {
        'title': 'Contract security compliance sweep',
        'outcome': 'GV-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Supply-Chain-Risk-Management-Plan#3-contract-security-requirements',
        'scope': ('Review every executed contract\'s compliance with its clauses, record each result in tools/contracts/contracts.yaml, and raise a finding in the supplier register for each gap.'),
        'triggers': 'a supplier incident, a failed assessment, or a lapsed CMMC certificate',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'GV-3.4.1': {
        'title': 'Hardware sourcing requirements annual review',
        'outcome': 'GV-3.4',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Supply-Chain-Risk-Management-Plan#5-sourcing-inspection-and-firmware-provenance',
        'scope': ('Confirm each manufacturer\'s authorized channels and each reseller authorization, and that provenance evidence still arrives with every delivery.'),
        'triggers': 'a new hardware supplier, a lapsed reseller authorization, or a counterfeit report',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'GV-2.1.2': {
        'title': 'Policy and plan annual review',
        'outcome': 'GV-2.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Governance-Program-Charter#1-policy-framework',
        'scope': ('Review each published policy, standard, and plan that falls due, with its owner, and record the review in its version history, as tools/policy/check.py reads it.'),
        'triggers': 'a new authorization framework, a change to the boundary, an incident, or an assessment finding',
        'due': [('2028', '2028-09-01', '2028-09-29'), ('2029', '2029-04-12', '2029-05-12')],
    },
    'GV-2.3.1': {
        'title': 'Security awareness briefing annual review',
        'outcome': 'GV-2.3',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Security-Awareness-and-Training-Procedures',
        'scope': ('Review the KESTREL briefing against the reporting paths, and confirm the DoD courses tracked in infra/identity/training.yaml are still current.'),
        'triggers': 'a new DoD course, a change to a reporting path, or an incident a user failed to report',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'GV-2.3.3': {
        'title': 'Role-based training curricula annual review',
        'outcome': 'GV-2.3',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Security-Awareness-and-Training-Procedures',
        'scope': ('Review each curriculum in infra/identity/training.yaml against its entitlement bundles and DoDM 8140.03 qualification.'),
        'triggers': 'a new role or bundle, or a change to DoDM 8140.03',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'DA-1.2.1': {
        'title': 'Attribute and policy schema annual review',
        'outcome': 'DA-1.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/Data-Management-Plan',
        'scope': ('Review infra/catalog/attributes.yaml against the label set, the personnel feeds, and the dissemination controls, and version the schema for any change.'),
        'triggers': 'a new label, a new dissemination control, or a new personnel attribute',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'AP-4.1.3': {
        'title': 'Branch protection compliance report',
        'outcome': 'AP-4.1',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Application-Security-Plan#5-release-gates',
        'scope': ('Publish the monthly branch protection compliance report from the governance scan, and send each drift and exception to its project owner and the PMO ISSE.'),
        'triggers': 'a new protected project, a branch protection exception, or a drift finding',
        'due': [('2028-09', '2028-10-01', '2028-10-08'), ('2028-10', '2028-11-01', '2028-11-08'), ('2028-11', '2028-12-01', '2028-12-08'), ('2028-12', '2029-01-01', '2029-01-08')],
    },
    'DA-3.5.4': {
        'title': 'Key escrow recovery rehearsal',
        'outcome': 'DA-3.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Key-Escrow-and-Recovery',
        'scope': ('Rehearse an escrow recovery at the alternate site for one escrowed key class, with three separate role holders, and record the result in infra/crypto/keys/escrow.yaml.'),
        'triggers': 'a change to the security world, a KeyControl rebuild, or a new escrowed key class',
        'due': [('2028', '2028-09-16', '2028-10-16')],
    },
    'DI-6.1.3': {
        'title': 'Configuration Management Plan annual review',
        'outcome': 'DI-6.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Review the CMP against what the platform actually runs, and revise any section that no longer matches. A revision returns to the Configuration Control Board.'),
        'triggers': 'a new root or platform, a change to a baseline, or a significant change',
        'due': [('2029', '2029-02-25', '2029-03-27')],
    },
    'DA-1.9.5': {
        'title': 'Data Management Plan annual review',
        'outcome': 'DA-1.9',
        'conmon': 'Periodic (Annual)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/Data-Management-Plan',
        'scope': ('Review the DMP against the active feeds, the retention schedule, and the media procedures, and revise anything that no longer matches.'),
        'triggers': 'a new feed, a change to a retention schedule, or a new information class',
        'due': [('2029', '2029-04-12', '2029-05-12')],
    },
    'RC-3.1.2': {
        'title': 'Recovery objectives against measured restores',
        'outcome': 'RC-3.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Compare each RTO and RPO with the restores and exercises measured that year, record the result in infra/backup/objective-validation.yaml, and revise any objective the results do not support.'),
        'triggers': 'a failed restore test, an exercise that misses an objective, or a change to a recovery tier',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'RK-1.1.2': {
        'title': 'Risk scoring training',
        'outcome': 'RK-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter',
        'scope': ('Train the ISSM, the ISSOs, and every team lead on the scoring methodology with current worked examples, and record attendance and misses in tools/risk/scoring-training.yaml.'),
        'triggers': 'a change to the methodology, a new team lead, or a pattern of scoring misses',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'GV-5.3.3': {
        'title': 'System Security Plan annual review',
        'outcome': 'GV-5.3',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Home',
        'scope': ('Review the SSP against the system as built with each capability lead, and record each proposed change in tools/ssp/reviews.yaml.'),
        'triggers': 'a significant change, an assessment finding, or a new phase',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'GV-5.5.3': {
        'title': 'Security categorization reassessment',
        'outcome': 'GV-5.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Home',
        'scope': ('Reassess the categorization against the CCSD and the system as built, and record the result in tools/authorization/categorization.yaml.'),
        'triggers': 'a new information type, a new mission, or a change to the boundary',
        'due': [('2029', '2029-05-31', '2029-06-30')],
    },
    'ID-3.2.6': {
        'title': 'Non-person entity account recertification',
        'outcome': 'ID-3.2',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Account-Management-Plan',
        'scope': ('Have each owning team attest that every service account, workload identity, and grant it owns is still needed at its current scope, and remove what is not.'),
        'triggers': 'a team change, a decommissioned service, or a right-sizing finding',
        'due': [('2028-H2', '2028-08-31', '2028-09-30'), ('2029-H1', '2029-02-28', '2029-03-31')],
    },
    'NE-2.7.8': {
        'title': 'Remote session disconnect exercise',
        'outcome': 'NE-2.7',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team, with the Security Team',
        'procedure': f'{WIKI}/Incident-Response-Plan',
        'scope': ('Exercise ending one account\'s remote desktop sessions and draining a pool with end_sessions.py, and record the time each step took.'),
        'triggers': 'a change to the host pools or the session API, or an incident that needed it',
        'due': [('2028', '2028-10-31', '2028-11-30')],
    },
    'GV-4.4.4': {
        'title': 'AI security posture review',
        'outcome': 'GV-4.4',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter',
        'scope': ('Present the generated posture tables in Section 8 of the charter to the review board, and record each decision the board takes on a measure that misses its target.'),
        'triggers': 'a new use case, a measure that misses its target, or a change to a model in production',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'AI-3.1.2': {
        'title': 'Training environment isolation review',
        'outcome': 'AI-3.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'ML Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Confirm the training clusters, the experimentation workspaces, and their identities still match infra/pipeline/training.yaml and the workspace register, and close any drift.'),
        'triggers': 'a new training cluster, a new workspace, or a change to a data grant',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'AI-4.4.2': {
        'title': 'Training code scan tuning review',
        'outcome': 'AI-4.4',
        'conmon': 'Periodic (Quarterly)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the training pipeline findings, false positives, and disabled rules, and record each tuning change in the policy exception register.'),
        'triggers': 'a new scanner version, a rule disabled for training code, or a missed finding',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'AI-4.6.2': {
        'title': 'Training dependency pin review',
        'outcome': 'AI-4.6',
        'conmon': 'Periodic (Monthly)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the pinned training dependencies against new advisories and upstream releases, and update each pin through a merge request.'),
        'triggers': 'a new advisory against a pinned package, or an upstream release the models need',
        'due': [('2028-10', '2028-11-01', '2028-11-08'), ('2028-11', '2028-12-01', '2028-12-08'), ('2028-12', '2029-01-01', '2029-01-08')],
    },
    'AI-4.8.2': {
        'title': 'Training fuzz findings review',
        'outcome': 'AI-4.8',
        'conmon': 'Periodic (Quarterly)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the fuzz findings in the training pipeline register, confirm each fix or acceptance, and add targets for new data loaders.'),
        'triggers': 'a new data loader, a new input format, or a crash in production',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'RK-3.2.2': {
        'title': 'Business impact analysis',
        'outcome': 'RK-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter',
        'scope': ('Repeat the business impact analysis with each mission owner, and record each process and its confirmed objectives in infra/inventory/business-impact.yaml.'),
        'triggers': 'a new mission process, a change to the fleet, or a recovery that missed its objective',
        'due': [('2029', '2029-07-05', '2029-08-04')],
    },
    'RC-1.5.2': {
        'title': 'Backup policy standard review',
        'outcome': 'RC-1.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Review each backup policy, its guarantee, and its captures against the recovery objectives, and revise the policies and the Section 4 table together.'),
        'triggers': 'a change to a recovery tier, a new data store type, or a failed restore',
        'due': [('2029', '2029-07-05', '2029-08-04')],
    },
    'RC-1.7.2': {
        'title': 'Backup coverage gap review',
        'outcome': 'RC-1.7',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Run the coverage report from infra/backup/monitor.py, and update each gap in infra/backup/coverage-gaps.yaml with its owner and due date.'),
        'triggers': 'a new system, a new gap, or a gap past its due date',
        'due': [('2028-10', '2028-11-01', '2028-11-08'), ('2028-11', '2028-12-01', '2028-12-08'), ('2028-12', '2029-01-01', '2029-01-08')],
    },
    'RC-3.2.1': {
        'title': 'Restore testing strategy review',
        'outcome': 'RC-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Review the restore testing strategy, its quarterly sample, and its results, and revise infra/backup/restore-testing.yaml.'),
        'triggers': 'a failed restore test, a new recovery tier, or a new backup platform',
        'due': [('2029', '2029-07-05', '2029-08-04')],
    },
    'RC-3.2.2': {
        'title': 'Quarterly restore test',
        'outcome': 'RC-3.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team, with Fleet Operations',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Restore the quarter\'s sample from the strategy, measure each restore against its objective, and record the results in infra/backup/restore-tests/.'),
        'triggers': 'a failed restore, a new backup platform, or a change to an objective',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'AP-2.2.2': {
        'title': 'Paved road catalog review',
        'outcome': 'AP-2.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Review the paved road catalog and its templates against new advisories and the application security rules, and update each template\'s pinned versions.'),
        'triggers': 'a new advisory against a template, a new language, or a change to the rules',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'NE-2.12.4': {
        'title': 'PPSM recertification',
        'outcome': 'NE-2.12',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Ports-Protocols-and-Services-Matrix',
        'scope': ('Revalidate every PPS entry with its owning team, retire entries no longer justified, and record the cycle in infra/network/ppsm-recertification/.'),
        'triggers': 'a new interconnection, a retired service, or a change to a CAL category',
        'due': [('2029', '2029-01-02', '2029-02-28')],
    },
    'AI-4.2.2': {
        'title': 'Training platform access review',
        'outcome': 'AI-4.2',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/Account-Management-Plan',
        'scope': ('Review every grant and finding in the access section of infra/pipeline/training.yaml, the custom roles and their holders, and the model registry write permission against 180 days of use, and revoke each unused grant.'),
        'triggers': 'a new pipeline identity, a new custom role, or a finding closed',
        'due': [('2028-H2', '2028-10-01', '2028-12-31')],
    },
    'NE-3.2.5': {
        'title': 'IDPS signature tuning review',
        'outcome': 'NE-3.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Review each narrowing in the tuning section of infra/network/threat-prevention.yaml against the quarter\'s matches, remove narrowings no longer needed, and record the review in infra/network/tuning-reviews/.'),
        'triggers': 'a new signature set, a false positive that blocks a mission flow, or a missed detection',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'AP-5.2.2': {
        'title': 'STIG risk tracking review',
        'outcome': 'AP-5.2',
        'conmon': 'Periodic (Monthly)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Review the STIG register built from each fielded release, confirm every open finding is bound to a POA&M item, and escalate each missed milestone or category over tolerance.'),
        'triggers': 'a new fielded release, a missed milestone, or a category over tolerance',
        'due': [('2028-10', '2028-11-01', '2028-11-08'), ('2028-11', '2028-12-01', '2028-12-08'), ('2028-12', '2029-01-01', '2029-01-08')],
    },
    'AP-5.4.1': {
        'title': 'Registry hygiene check',
        'outcome': 'AP-5.4',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Confirm the weekly registry hygiene job ran, review what it deleted and what it held, and fix any run that failed.'),
        'triggers': 'a failed hygiene run, a new repository, or a change to the retention windows',
        'due': [('2028-10', '2028-11-01', '2028-11-08'), ('2028-11', '2028-12-01', '2028-12-08'), ('2028-12', '2029-01-01', '2029-01-08')],
    },
    'AP-5.4.2': {
        'title': 'Registry hygiene report review',
        'outcome': 'AP-5.4',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Review the monthly hygiene reports, the items held past their window, and the applications below the rollback depth, and revise the retention section of infra/artifactory/repositories.yaml.'),
        'triggers': 'a release missing from the registry, an application below its rollback depth, or a change to the windows',
        'due': [('2028-Q4', '2028-10-01', '2028-12-31')],
    },
    'RS-1.1.1': {
        'title': 'Cloud incident runbook review',
        'outcome': 'RS-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Incident-Response-Runbooks',
        'scope': ('Review each cloud runbook in infra/response/runbooks.yaml against the year\'s incidents and exercises, the Defender plans bound in threat-protection.yaml, and the IRP version, and revise any step that no longer holds.'),
        'triggers': 'a new Defender plan, a cloud incident, or an IRP revision',
        'due': [('2029', '2029-01-03', '2029-02-03')],
    },
    'RS-1.1.3': {
        'title': 'AI incident runbook review',
        'outcome': 'RS-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Incident-Response-Runbooks',
        'scope': ('Review each AI runbook against the AI incident types in IRP Section 2, the use cases in service, and the year\'s AI incidents and exercises, and revise any step that no longer holds.'),
        'triggers': 'a new AI use case, an AI incident, or an IRP revision',
        'due': [('2029', '2029-01-03', '2029-02-03')],
    },
    'RS-2.4.1': {
        'title': 'Business impact classification review',
        'outcome': 'RS-2.4',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Incident-Response-Plan',
        'scope': ('Review each rating in infra/inventory/criticality.yaml against the business impact analysis, the coverage systems, and the data catalog, and keep the mission-critical count within its cap.'),
        'triggers': 'a new system or data store, a change to the business impact analysis, or a mission change',
        'due': [('2029', '2029-07-05', '2029-08-04')],
    },
    'RC-4.1.3': {
        'title': 'Contingency plan review',
        'outcome': 'RC-4.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team, with Fleet Operations',
        'procedure': f'{WIKI}/Contingency-Plan#periodic-review-and-revision',
        'scope': ('Review the Contingency Plan against the year\'s tests, exercises, and disruptions, the coverage baseline, and the business impact analysis. Revise it, route the revision to the board, and circulate the approved plan.'),
        'triggers': 'a disruption, a failed restore test, a new system, or a change to the recovery objectives',
        'due': [('2029', '2029-08-11', '2029-09-11')],
    },
    'RC-4.1.4': {
        'title': 'Contingency roster review',
        'outcome': 'RC-4.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team, with Fleet Operations',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Confirm every role in tools/contingency/plan.yaml has a current holder and alternate, call each listed contact, and reprint the roster.'),
        'triggers': 'a change to someone on the roster',
        'due': [('2029', '2029-08-11', '2029-09-11')],
    },
    'RC-4.1.5': {
        'title': 'Contingency sharing rules review',
        'outcome': 'RC-4.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team, with Fleet Operations',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Review the distribution holders and the disclosure rules in tools/contingency/plan.yaml with the foreign disclosure officer, and confirm each holder still needs the portions it receives.'),
        'triggers': 'a new partner, a new holder, or a disclosure made during a disruption',
        'due': [('2029', '2029-08-11', '2029-09-11')],
    },
    'AI-1.4.2': {
        'title': 'AI component catalog review',
        'outcome': 'AI-1.4',
        'conmon': 'Periodic (Annual)',
        'team': 'ML Team',
        'procedure': f'{WIKI}/AI-Component-Catalog',
        'scope': ('Review every entry in tools/ai/catalog.yaml for its publisher, its version, its known weaknesses, and its use, and suspend or remove any that no longer qualifies.'),
        'triggers': 'a vulnerability in a catalog component, a publisher change, or a suspension',
        'due': [('2029', '2028-12-15', '2029-01-15')],
    },
    'AI-1.4.4': {
        'title': 'AI component request process review',
        'outcome': 'AI-1.4',
        'conmon': 'Periodic (Annual)',
        'team': 'ML Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the year\'s component requests against their service level, and revise the evidence the request process asks for.'),
        'triggers': 'a request returned for missing evidence or a missed service level',
        'due': [('2029', '2028-12-15', '2029-01-15')],
    },
    'AI-10.1.3': {
        'title': 'AI/ML Security Plan review',
        'outcome': 'AI-10.1',
        'conmon': 'Periodic (Annual)',
        'team': 'ML Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the AISP against the use cases in service, the catalog, the year\'s AI incidents and test results, and the AI regulatory mapping, and record the review in tools/ai/aisp-reviews.yaml.'),
        'triggers': 'a new use case, a change in AI guidance, or an AI incident',
        'due': [('2029', '2029-11-15', '2029-12-15')],
    },
    'GV-4.5.1': {
        'title': 'AI regulatory gap analysis',
        'outcome': 'GV-4.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-Regulatory-Mapping',
        'scope': ('Repeat the gap analysis in tools/ai/regulatory.yaml for each instrument and use case, and record a disposition for each gap.'),
        'triggers': 'a new instrument, a new use case, or a revised requirement',
        'due': [('2029', '2029-11-15', '2029-12-15')],
    },
    'GV-4.5.3': {
        'title': 'AI regulatory watch',
        'outcome': 'GV-4.5',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-Regulatory-Mapping',
        'scope': ('Screen new and revised DoD and NIST AI guidance, record each screening in the watch log, and add any requirement that applies.'),
        'triggers': 'a new or revised AI instrument',
        'due': [('2028-Q4', '2028-12-01', '2029-01-15')],
    },
    'RC-1.6.3': {
        'title': 'Backup health check review',
        'outcome': 'RC-1.6',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Confirm the month\'s Veeam health checks ran on every job kind and the cloud copies passed their MD5 checks, and fix each failure.'),
        'triggers': 'a failed health check or a new job kind',
        'due': [('2029-01', '2029-01-01', '2029-01-31')],
    },
    'RC-1.1.2': {
        'title': 'Backup coverage gap analysis',
        'outcome': 'RC-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Repeat the gap analysis across the supported, unsupported, and OT and legacy workstreams in infra/backup/coverage.yaml, and record each gap with its owner and disposition.'),
        'triggers': 'a new system, a new workstream, or a failed restore',
        'due': [('2029', '2029-09-01', '2029-09-30')],
    },
    'RC-1.1.3': {
        'title': 'Backup coverage strategy review',
        'outcome': 'RC-1.1',
        'conmon': 'Periodic (Annual)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Contingency-Plan',
        'scope': ('Review the coverage strategy, reissue the baseline version to the policies, jobs, and exports, and refresh the systems fingerprint.'),
        'triggers': "a change to a system's objective, mechanism, or workstream",
        'due': [('2029', '2029-09-01', '2029-09-30')],
    },
    'NE-2.10.6': {
        'title': 'Cross domain solution reassessment',
        'outcome': 'NE-2.10',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Confirm the cross domain solution\'s accreditation and Baseline List entry, review the release rules and filters against the year\'s transfers, and record the provider\'s reassessment.'),
        'triggers': 'a new data type, a change to the guard, or a transfer released in error',
        'due': [('2029', '2029-03-01', '2029-03-31')],
    },
    'DE-3.2.4': {
        'title': 'Alert record retention review',
        'outcome': 'DE-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Review the alert record retention in infra/splunk/platform.yaml against the index sizes, and restore one archived alert record to prove it can be read.'),
        'triggers': 'a new index, a change to the license, or a failed restore',
        'due': [('2029', '2029-10-01', '2029-10-31')],
    },
    'GV-2.3.2': {
        'title': 'Simulated social engineering exercise',
        'outcome': 'GV-2.3',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Security-Awareness-and-Training-Procedures',
        'scope': ('Run the service desk pretext test, collect the two enterprise phishing results, and assign the refresher to each person who failed.'),
        'triggers': 'a successful social engineering attack or a new team',
        'due': [('2029-H1', '2029-03-01', '2029-04-30')],
    },
    'AP-5.11.3': {
        'title': 'Evidence export review',
        'outcome': 'AP-5.11',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Confirm the quarter\'s OSCAL assessment results exported cleanly, review the stale evidence report, and fix each collection job that missed its window.'),
        'triggers': 'a failed export or a stale artifact',
        'due': [('2028-Q4', '2028-11-01', '2029-01-31')],
    },
    'RS-1.4.2': {
        'title': 'Security contact review',
        'outcome': 'RS-1.4',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Incident-Response-Plan',
        'scope': ('Review every record in infra/response/contacts.yaml, confirm each provider portal still shows the listed contacts, and send a test message to every role address.'),
        'triggers': 'a Security Team rotation change, a provider added or removed, or a role address change',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'RS-1.3.1': {
        'title': 'Incident response tabletop exercise',
        'outcome': 'RS-1.3',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Incident-Response-Plan',
        'scope': ('Run the scheduled tabletop in infra/response/exercises.yaml with its listed roles, record when it was held, and enter each unresolved decision in the improvement register.'),
        'triggers': 'a major IRP revision or a new incident type',
        'due': [('2029-H1', '2028-12-01', '2029-03-31')],
    },
    'RS-3.7.1': {
        'title': 'Lessons learned framework review',
        'outcome': 'RS-3.7',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Incident-Response-Plan',
        'scope': ('Review the lessons learned framework in IRP Section 7 and the review terms in infra/response/improvements.yaml against the year of reviews and exercises.'),
        'triggers': 'a severity 1 incident or a change to the IRP severity table',
        'due': [('2029', '2029-11-01', '2029-11-30')],
    },
    'AI-2.2.1': {
        'title': 'Annotation source review',
        'outcome': 'AI-2.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review every annotation source in infra/catalog/annotation-sources.yaml, its feed, its sign-in, and the IL6 release records, and confirm no outside labeling service is in use.'),
        'triggers': 'a new source, a proposed outside labeling service, a change to the IL6 release process, or a label poisoning finding',
        'due': [('2029', '2029-02-01', '2029-02-28')],
    },
    'AP-2.10.2': {
        'title': 'High-risk change criteria review',
        'outcome': 'AP-2.10',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Review the high-risk change criteria and the CODEOWNERS adversarial review section against the year of adversarial reviews and incidents.'),
        'triggers': 'a security incident traced to a merged change or a new kind of high-risk component',
        'due': [('2029', '2029-08-01', '2029-08-31')],
    },
    'AP-5.1.2': {
        'title': 'Architecture risk trend review',
        'outcome': 'AP-5.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Run the design risk trend report on the risk register, and bring each design risk past its review date or above tolerance to the quarterly review of the register for escalation.'),
        'triggers': 'a new accepted design risk or an expiring acceptance',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'RK-1.3.3': {
        'title': 'Risk register review',
        'outcome': 'RK-1.3',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Risk-Register',
        'scope': ('Work the risk register with every open entry owner present, re-score changed entries, close completed ones, send untreated ones to the Risk Acceptance Process, record the review, and report the register to the steering committee.'),
        'triggers': 'a risk rated above tolerance or a new intake route',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'GV-1.4.3': {
        'title': 'Steering committee meeting',
        'outcome': 'GV-1.4',
        'conmon': 'Periodic (Monthly)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Governance-Program-Charter',
        'scope': ('Hold the monthly steering committee meeting with quorum, carry forward every open item, record decisions and actions with an owner and due date in tools/governance/steering.yaml, and review the leadership posture dashboard.'),
        'triggers': 'an urgent escalation from the ISSM, which brings an out-of-cycle meeting within two business days',
        'due': [('2028-10', '2028-10-24', '2028-10-31'), ('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'GV-3.5.3': {
        'title': 'SCRM plan review',
        'outcome': 'GV-3.5',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office',
        'procedure': f'{WIKI}/Supply-Chain-Risk-Management-Plan',
        'scope': ('Review the SCRM plan against the open supplier findings, the dependency map refresh, and the trigger events recorded since the last review.'),
        'triggers': 'a Tier 1 supplier change of ownership, a new Tier 1 supplier, or a supply chain incident, each decided within 30 days',
        'due': [('2029', '2029-09-18', '2029-10-18')],
    },
    'RK-3.1.2': {
        'title': 'Remediation forum report',
        'outcome': 'RK-3.1',
        'conmon': 'Periodic (Monthly)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter',
        'scope': ('Run the weekly remediation forum in rank order against each team stated capacity, record each deviation with its reason and approver, and report the month of deviations to the steering committee.'),
        'triggers': 'a cross-team deviation, or a deferred directive or known exploited item, which goes to the steering committee',
        'due': [('2028-10', '2028-10-24', '2028-10-31'), ('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'RK-3.1.3': {
        'title': 'Remediation ranking recalibration',
        'outcome': 'RK-3.1',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Risk-Management-Program-Charter',
        'scope': ('Recalibrate the ranking model in tools/risk/ranking.yaml against the deviation log and the flaws exploited that quarter, raise its version on any change, and re-rank the backlog.'),
        'triggers': 'three deviations in one direction, or a change to the risk scales, tolerance bands, VPMP tiers, or mission criticality ratings',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'ID-5.2.1': {
        'title': 'AMP reconciliation',
        'outcome': 'ID-5.2',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team (Tier 0 administrators)',
        'procedure': f'{WIKI}/Account-Management-Plan',
        'scope': ('Export the Entra ID settings, the access package policies, the CyberArk safes and members, and the domain password policy from a privileged access workstation, run amp_reconcile.py --live, attach the variance report, and enter each variance in the register.'),
        'triggers': 'a variance open 30 days, which goes to the ISSM for a POA&M item or a risk acceptance',
        'due': [('2028-10', '2028-10-24', '2028-10-31'), ('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'DE-2.2.6': {
        'title': 'Data service enumeration',
        'outcome': 'DE-2.2',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Platform Team, with the Security Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Export the subscriptions data resources with Resource Graph and run check_data_services.py against that export, classing any new data service before it is used.'),
        'triggers': 'a new data service type, or a service the register lists as not adopted appearing in a subscription',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'AI-2.3.2': {
        'title': 'Raw training data access re-attestation',
        'outcome': 'AI-2.3',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Data Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Have the Data Team lead and the privacy officer re-attest each member of the raw staging prefix group, and remove anyone no longer reviewing frames.'),
        'triggers': 'a reviewer leaving the Data Team, or a change to the person-detection model',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'AI-4.11.2': {
        'title': 'Training pipeline abuse case execution',
        'outcome': 'AI-4.11',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Execute every case in tools/ai/abuse-cases.yaml with the Security Team, record each result, and open a finding for each failure.'),
        'triggers': 'a new case from a threat model review, or a change to the training platform',
        'due': [('2029-H1', '2029-01-01', '2029-06-30')],
    },
    'AI-4.16.2': {
        'title': 'Training audit workflow review',
        'outcome': 'AI-4.16',
        'conmon': 'Periodic (Quarterly)',
        'team': 'ML Team, on Platform Team tooling',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the quarter of weekly ISSO training audit reviews with the ISSO, confirm each finding was worked, and adjust the review searches.'),
        'triggers': 'a training audit finding the weekly review missed',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'NE-1.5.6': {
        'title': 'Segmentation enforcement test',
        'outcome': 'NE-1.5',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Platform Team, with the Security Team',
        'procedure': f'{WIKI}/Configuration-Management-Plan',
        'scope': ('Place a probe in each source group in the validation section of infra/network/segments.yaml, run segmentation_probe.py for every path, confirm every path is refused, and record each open path as a POA&M item.'),
        'triggers': 'a new spoke, subnet, or data segment, or a rule base change that crosses the vendor split or the dev/test boundary',
        'due': [('2029-H1', '2029-01-04', '2029-02-28')],
    },
    'GV-4.2.2': {
        'title': 'Program-level AI threat assessment',
        'outcome': 'GV-4.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter',
        'scope': ('Rebuild the AI estate map, re-rank the attack classes on the risk charter, and enter any estate-wide weakness in the risk register.'),
        'triggers': 'an AI threat model change that alters the estate digest',
        'due': [('2029', '2029-09-01', '2029-10-18')],
    },
    'GV-4.3.1': {
        'title': 'Responsible AI policy review',
        'outcome': 'GV-4.3',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter',
        'scope': ('Review the responsible AI policy commitments and re-map each one to the SADD outcomes or an owned gap.'),
        'triggers': 'a change to any AI or GV-4 outcome',
        'due': [('2029', '2029-09-01', '2029-10-18')],
    },
    'GV-4.7.3': {
        'title': 'Security assistant fallback exercise',
        'outcome': 'GV-4.7',
        'conmon': 'Periodic (Annual)',
        'team': 'Security Team (ISSM)',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter',
        'scope': ('Exercise triage without the assistant from the raw finding under IRP Section 2, and review the decision rule and data boundary.'),
        'triggers': 'a change to the assistant model, its data boundary, or the triage playbooks',
        'due': [('2029', '2029-01-01', '2029-03-31')],
    },
    'GV-4.7.4': {
        'title': 'Security assistant accuracy sample',
        'outcome': 'GV-4.7',
        'conmon': 'Periodic (Quarterly)',
        'team': 'Security Team',
        'procedure': f'{WIKI}/AI-ML-Governance-Charter',
        'scope': ('Sample 50 assistant summaries against their findings, record misses and unsupported claims in tools/ai/assistant-samples.yaml, and suspend the assistant past either threshold.'),
        'triggers': 'a model version change, which brings a fresh sample',
        'due': [('2029-Q1', '2029-01-01', '2029-03-31')],
    },
    'AI-3.4.1': {
        'title': 'ML source access review',
        'outcome': 'AI-3.4',
        'conmon': 'Periodic (Semi-Annual)',
        'team': 'Platform Team, with the Security Team',
        'procedure': f'{WIKI}/AI-ML-Security-Plan',
        'scope': ('Review the membership of the ML Team repositories against the data scientist bundle and confirm the group settings read back as set.'),
        'triggers': 'a departure from the ML Team, or a new ML Team repository',
        'due': [('2029-H1', '2029-01-01', '2029-06-30')],
    },
    'AP-5.6.3': {
        'title': 'Vulnerability posture report',
        'outcome': 'AP-5.6',
        'conmon': 'Periodic (Monthly)',
        'team': 'Platform Team, with the Security Team',
        'procedure': f'{WIKI}/Application-Security-Plan',
        'scope': ('Run the monthly findings report, open each team its confidential cut, and report the ranked backlog and its trend to the steering committee.'),
        'triggers': 'a known exploited finding or a missed tier, which goes to the ISSM at once',
        'due': [('2028-11', '2028-11-23', '2028-11-30'), ('2028-12', '2028-12-24', '2028-12-31')],
    },
    'DA-3.2.2': {
        'title': 'CNSA 2.0 transition plan review',
        'outcome': 'DA-3.2',
        'conmon': 'Periodic (Annual)',
        'team': 'Program Office (PMO ISSE)',
        'procedure': f'{WIKI}/Key-Management-Plan',
        'scope': ('Review every transition step, gate, and milestone against the cryptographic inventory and the supplier roadmaps, and revise KMP Section 1 for any missed milestone.'),
        'triggers': 'a missed milestone, or a change to NSA guidance on CNSA 2.0',
        'due': [('2029', '2029-10-04', '2029-11-03')],
    },
}
PATH = os.path.join(I.STATE, 'recurring.json')


def main():
    have = json.load(open(PATH, encoding='utf-8')) if os.path.exists(PATH) else {}
    sh = json.load(open(os.path.join(I.STATE, 'shared.json'), encoding='utf-8'))
    pid, fields = sh['project']['id'], sh['project']['fields']
    q = 'query($p:ID!){node(id:$p){... on ProjectV2{field(name:"Status"){... on ProjectV2SingleSelectField{id options{id name}}}}}}'
    sf = I.graphql(q, p=pid)['node']['field']
    status = {o['name']: o['id'] for o in sf['options']}
    repo = f'/repos/{I.OWNER}/{I.NAME}'
    labels = {l['name'] for l in I.api('GET', f'{repo}/labels?per_page=100')}
    if 'recurring' not in labels:
        I.api('POST', f'{repo}/labels', {'name': 'recurring', 'color': '5a7896',
                                         'description': 'One cycle of a periodic control'})
    for key, c in CYCLES.items():
        st = json.load(open(os.path.join(I.STATE, f'{key[:2]}.json'), encoding='utf-8'))
        parent = st['issues'][key]
        for cycle, start, due in c['due']:
            ck = f'{key}@{cycle}'
            if ck in have:
                continue
            body = '\n'.join([
                f"**Cycle:** {cycle}, due {due}", '',
                f"**Activity:** [{key}](https://github.com/{I.OWNER}/{I.NAME}/issues/{parent['number']}), "
                f"whose procedure this cycle follows: [{c['procedure'].split('#')[0].rsplit('/', 1)[1].replace('-', ' ')}]({c['procedure']})", '',
                c['scope'], '',
                f"Also run it early on {c['triggers']}.", '',
                f'**Done when** the review record is filed at `evidence/{key}/{cycle}.md` and linked here.'])
            iss = I.api('POST', f'{repo}/issues', {'title': f"{key} cycle {cycle}: {c['title']}", 'body': body,
                                                   'labels': ['recurring', f'focus area: {key[:2]}', 'notional']})
            I.api('POST', f"{repo}/issues/{parent['number']}/sub_issues", {'sub_issue_id': iss['id']})
            item = I.graphql('mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){item{id}}}',
                             p=pid, c=iss['node_id'])['addProjectV2ItemById']['item']['id']
            sets = [(sf['id'], {'singleSelectOptionId': status['Backlog']}),
                    (fields['Outcome ID']['id'], {'text': c['outcome']}),
                    (fields['ConMon Activity']['id'], {'singleSelectOptionId': fields['ConMon Activity']['options'][c['conmon']]}),
                    (fields['Team']['id'], {'singleSelectOptionId': fields['Team']['options'][c['team']]}),
                    (fields['Start Date']['id'], {'date': start}),
                    (fields['Target Date']['id'], {'date': due})]
            for fid, val in sets:
                I.graphql('mutation($p:ID!,$i:ID!,$f:ID!,$v:ProjectV2FieldValue!){updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,value:$v}){projectV2Item{id}}}',
                          p=pid, i=item, f=fid, v=val)
            have[ck] = {'number': iss['number'], 'item': item, 'due': due}
            json.dump(have, open(PATH, 'w', encoding='utf-8', newline='\n'), indent=1)
            print(f"  {ck}: issue #{iss['number']}, due {due}")
    print(f'{len(have)} cycle issues on the board')


def close(ck, as_of):
    have = json.load(open(PATH, encoding='utf-8'))
    if ck not in have:
        sys.exit(f'{ck} is not on the board')
    key, cycle = ck.split('@')
    record = os.path.join(I.REPO_ROOT, 'evidence', key, f'{cycle}.md')
    if not os.path.exists(record):
        sys.exit(f'{ck} has no record at evidence/{key}/{cycle}.md')
    sh = json.load(open(os.path.join(I.STATE, 'shared.json'), encoding='utf-8'))
    pid = sh['project']['id']
    q = 'query($p:ID!){node(id:$p){... on ProjectV2{field(name:"Status"){... on ProjectV2SingleSelectField{id options{id name}}}}}}'
    sf = I.graphql(q, p=pid)['node']['field']
    done = {o['name']: o['id'] for o in sf['options']}['Done']
    I.graphql('mutation($p:ID!,$i:ID!,$f:ID!,$v:ProjectV2FieldValue!){updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,value:$v}){projectV2Item{id}}}',
              p=pid, i=have[ck]['item'], f=sf['id'], v={'singleSelectOptionId': done})
    repo = f'/repos/{I.OWNER}/{I.NAME}'
    link = f'{I.BLOB}/evidence/{key}/{cycle}.md'
    I.api('POST', f"{repo}/issues/{have[ck]['number']}/comments", {'body': f'Done as of {as_of}. Record: [evidence/{key}/{cycle}.md]({link})'})
    I.api('PATCH', f"{repo}/issues/{have[ck]['number']}", {'state': 'closed', 'state_reason': 'completed'})
    have[ck]['closed'] = as_of
    json.dump(have, open(PATH, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(f'  {ck} closed as of {as_of}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'close':
        close(sys.argv[2], sys.argv[sys.argv.index('--as-of') + 1])
    else:
        main()
