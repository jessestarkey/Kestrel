# SCA-2030-07: The SCA's Year 1 Family Determinations, the Terms for Retiring ASR-2030-02-F01, and the 2030-Q3 Schedule

> **Notional system.** KESTREL is fictional. This record shows what an assessor's year 1 family determinations and forward schedule hold.

| Field | Value |
|---|---|
| Party | The Independent Assessment Branch (notional), the SCA, reporting to the government AO |
| Lead assessor | Colette Marchetti (notional) |
| Assessors | Anselm Varga, cloud and identity, for year-1-2029, and Imogen Thrale, data center and fleet, for year-1-sc-2029 (both notional) |
| Record date | 2030-07-24, on the demo clock |
| Delivered to | The government AO and Marcus Oyelaran, ISSM |
| Answers | The two year 1 family cycles committed in SCA-2030-06 (`evidence/CO-2.3.2/delivery-sca-2030-06.md`), ASR-2030-02-F01, and the 2030-Q3 cycles |
| Basis | The repository as it stood on 2030-06-30, with the repository checks the branch ran on 2030-07-14. No live system was examined and no person was interviewed |

## 1. Summary

| Item | Result |
|---|---|
| year-1-2029, Anselm Varga | Delivered 2030-07-24. 105 controls determined, 99 Satisfied and 6 Other Than Satisfied |
| year-1-sc-2029, Imogen Thrale | Delivered 2030-07-24. 31 controls determined, 27 Satisfied and 4 Other Than Satisfied |
| 2030-Q2 determinations | Three controls revised to Other Than Satisfied, AC-6(5), SC-8(1), and SC-13, for records the branch missed in June |
| ASR-2030-02-F01 | Not retired. Section 7 states what the branch must see |
| quarterly-keys-2030-Q3 | Fieldwork 2030-09-08 to 2030-09-19, delivery 2030-09-26 |
| quarterly-privileged-2030-Q3 | Fieldwork 2030-09-01 to 2030-09-12, break-glass observation 2030-09-10, delivery 2030-09-24 |

Both year 1 cycles are delivered on the date the branch committed on 2030-06-30. They are 24 days past their calendar due date of 2030-06-30. That is inside the program's 30-day slip threshold, and the branch already reported the shortfall to the government AO under SAP-2029-01-R1. The ISSM therefore has no slip to report for either cycle.

This record raises three new findings, which are F01 at Low due 2030-09-30, F02 at Medium due 2030-08-31, and F03 at Low due 2030-10-31. Eight Other Than Satisfied results rest on weaknesses the POA&M already tracks, and only SC-28(1) among them also carries a new finding.

## 2. Scope and Method

Each cycle covers every control the SCTM designates System-Specific or Hybrid in its families. The branch read SCTM 0.103 of 2030-06-29 in `docs/05-sctm/index.md` and counted rows the same way `tools/compliance/check_assessments.py` builds the calendar. That gives 105 controls in AC, IA, AU, PE, PS, and PT, and 31 in SC. Inherited controls stay with each provider's package under its own renewal.

The method is examination of the records alone. For each control the branch read every evidence record its SCTM row links and the latest cycle record of each periodic activity. It also read the open POA&M items in `tools/poam/poam.yaml` and the program's own inspection and audit results. Where ASR-2030-01 or a 2030-Q2 cycle already determined a control, the branch shares that result unless a later record changes it. No fieldwork record existed for either cycle before this one, as SCA-2030-06 stated.

The branch also ran the repository's own checks against the committed configuration on 2030-07-14. Every `check_` script directly under `infra/identity/`, `infra/crypto/`, and `infra/network/` passed, and so did `infra/splunk/check.py`. The branch also ran `tools/evidence/completeness.py` for each of the two cycles. It reported no missing and no stale control in either cycle, with one stale record, `ID-1.2.6`.

That run answers a point the inspection team left open. The CRI-2030-014 team could not rerun the year-1-2029 completeness report (`evidence/CO-3.2.3/delivery-followup-cri-2030-014.yaml`). The branch's own run shows that the report itself completes for this cycle. The branch does not know why the team's run failed and does not decide that question.

A control is Satisfied when its records show it implemented correctly, operating as intended, and producing the intended outcome. Otherwise it is Other Than Satisfied, and the row names the weakness and its evidence path. As in ASR-2030-01, an artifact a record marks Notional counts as present, as the record describes it.

## 3. year-1-2029, Anselm Varga

In the tables, S means Satisfied and OTS means Other Than Satisfied. Where a row lists more than three evidence records, the table names the first three and the branch read them all.

| Control | Determination | Basis | Evidence examined | Finding or item |
|---|---|---|---|---|
| AC-1 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/GV-1.1.2/README.md`, `evidence/ID-5.1.1/README.md`, `evidence/ID-5.1.2/README.md` |  |
| AC-2 | OTS | The monthly vendor sponsor review has no cycle record since it was built on 2028-01-29, and the completeness report lists `ID-1.2.6` as stale | `evidence/ID-1.2.6/README.md`, `infra/identity/external-trust.yaml` | ASR-2030-03-F01 (new) |
| AC-2(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.5/README.md`, `evidence/ID-1.8.1/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| AC-2(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.5.3/README.md`, `evidence/ID-4.5.6/README.md`, `evidence/ID-4.6.1/README.md`, and `infra/identity/check_break_glass.py` passed |  |
| AC-2(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.8.2/README.md`, `evidence/ID-1.8.3/2030-06.md`, `evidence/ID-3.2.6/2030-H1.md`, and `infra/identity/check_hygiene.py` passed |  |
| AC-2(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-2.1.4/README.md`, and `infra/identity/check_tiering_monitor.py` passed |  |
| AC-2(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.5/README.md`, and `infra/identity/check_sessions.py` passed |  |
| AC-2(11) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.5.1/README.md`, `evidence/ID-2.5.2/README.md`, and `infra/identity/check_adaptive_access.py` passed |  |
| AC-2(12) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-1.5.2/2029.md`, `evidence/DE-1.6.1/README.md`, `evidence/DE-1.6.2/README.md` |  |
| AC-2(13) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/RS-3.2.2/README.md` |  |
| AC-3 | OTS | The Confluence shared home still mounts without a credential, and milestone 2 is due 2030-09-30 | POAM-2029-001 in `tools/poam/poam.yaml`, TPF-2030-002 | ASR-2030-01-F05, POAM-2029-001 |
| AC-3(14) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.1.3/README.md` |  |
| AC-4 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-8.7.2/README.md`, `evidence/AP-2.17.1/README.md`, `evidence/AP-2.17.2/README.md`, and `infra/network/check_flows.py` passed |  |
| AC-4(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.4.8/README.md`, and `infra/network/check_decryption.py` passed |  |
| AC-5 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AP-4.3.2/README.md`, `evidence/DA-3.6.1/README.md` |  |
| AC-6 | OTS | The route check that ACC-2029-001 requires is not built, and the training platform roles stay over-scoped | POAM-2030-029 milestone 3, POAM-2030-032, `infra/pipeline/training.yaml` | ASR-2030-01-F09, POAM-2030-029, POAM-2030-032 |
| AC-6(1) | S | Shared with the 2030-Q2 privileged access cycle | `evidence/DA-3.10.1/README.md`, `evidence/DA-3.10.2/README.md`, `evidence/DI-1.4.1/README.md`, and `infra/identity/check_roles.py` passed |  |
| AC-6(2) | S | Shared with the 2030-Q2 privileged access cycle | `evidence/ID-4.2.3/README.md`, `evidence/ID-4.2.4/README.md`, and `infra/identity/check_privileged.py` passed |  |
| AC-6(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.2.2/README.md`, `evidence/ID-4.2.4/README.md`, and `infra/identity/check_privileged.py` passed |  |
| AC-6(5) | OTS, revised | runner-ml holds Contributor on the whole ML Dev/Test subscription, and the ML Cloud Administrators can activate Contributor over the training cluster. The item opened on 2030-05-31 | POAM-2030-032, `evidence/AI-3.1.2/2030-Q1.md` | POAM-2030-032. Revises the 2030-Q2 result, see Section 5 |
| AC-6(7) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.9.1/2030.md`, `evidence/ID-1.9.2/README.md`, `evidence/ID-1.9.3/README.md`, and `infra/identity/check_access_reviews.py` passed |  |
| AC-6(9) | S | Shared with the 2030-Q2 privileged access cycle | `evidence/DA-3.6.2/README.md`, and `infra/identity/check_privileged.py` passed |  |
| AC-6(10) | S | Shared with the 2030-Q2 privileged access cycle | `evidence/ID-4.1.3/README.md`, and `infra/identity/check_break_glass.py` passed |  |
| AC-7 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.8/README.md`, and `infra/identity/check_authentication.py` passed |  |
| AC-8 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.7/README.md`, and `infra/identity/check_authentication.py` passed |  |
| AC-10 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.8/README.md`, and `infra/identity/check_sessions.py` passed |  |
| AC-11 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.7/README.md`, and `infra/identity/check_sessions.py` passed |  |
| AC-11(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.7/README.md`, and `infra/identity/check_sessions.py` passed |  |
| AC-12 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.1/README.md`, `evidence/ID-2.6.3/README.md`, `evidence/ID-2.6.4/README.md`, and `infra/identity/check_sessions.py` passed |  |
| AC-14 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.4.5/2030.md` |  |
| AC-17 | S | Shared with ASR-2030-01 | `evidence/NE-2.7.4/README.md`, `evidence/NE-2.7.5/README.md`, and `infra/network/check_remote_access.py` passed |  |
| AC-17(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.7.3/README.md`, `evidence/NE-2.7.6/README.md`, and `infra/network/check_remote_access.py` passed |  |
| AC-17(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-2.3.2/README.md`, `evidence/NE-2.7.3/README.md`, and `infra/network/check_remote_access.py` passed |  |
| AC-17(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.13.3/README.md`, `evidence/NE-2.7.1/README.md`, and `infra/network/check_remote_access.py` passed |  |
| AC-17(4) | S | Accepted under POAM-2030-008 in SCA-2030-06. The re-tagged record carries its dated revision line | `evidence/ID-4.4.3/README.md`, and `infra/network/check_remote_access.py` passed |  |
| AC-18 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-1.8.1/README.md`, and `infra/network/check_wireless.py` passed |  |
| AC-18(1) | S | Accepted under POAM-2030-008 in SCA-2030-06 | `evidence/NE-2.8.1/README.md`, `evidence/NE-2.8.2/README.md`, and `infra/network/check_datalinks.py` passed |  |
| AC-18(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-1.8.1/README.md`, and `infra/network/check_wireless.py` passed |  |
| AC-18(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-1.8.4/README.md`, and `infra/network/check_wireless.py` passed |  |
| AC-20 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-4.1.1/README.md`, and `infra/identity/check_adaptive_access.py` passed |  |
| AC-20(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-4.1.1/README.md` |  |
| AC-20(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-4.1.1/README.md` |  |
| AC-21 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-1.2.6/README.md` |  |
| AC-22 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-1.7.3/README.md` |  |
| AU-1 | S | The CMP annual reviews of 2029 and 2030 read Section 15, the logging procedures (`evidence/DI-6.1.3/2030.md`). See observation O-2 | `evidence/DE-2.1.6/README.md`, `evidence/GV-1.1.2/README.md` |  |
| AU-2 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-1.8.1/README.md`, and `infra/splunk/check.py` passed |  |
| AU-3 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-2.4.5/README.md`, and `infra/splunk/check.py` passed |  |
| AU-3(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-2.4.5/README.md`, and `infra/splunk/check.py` passed |  |
| AU-3(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-2.4.5/README.md`, and `infra/splunk/check.py` passed |  |
| AU-4 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.2.1/README.md`, and `infra/splunk/check.py` passed |  |
| AU-5 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.3.3/README.md`, and `infra/splunk/check.py` passed |  |
| AU-5(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.3.3/README.md`, and `infra/splunk/check.py` passed |  |
| AU-5(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.3.3/README.md`, and `infra/splunk/check.py` passed |  |
| AU-6 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-1.8.1/README.md`, `evidence/DE-1.8.2/README.md`, `evidence/DE-3.1.3/README.md` |  |
| AU-6(1) | S | Shared with ASR-2030-01 | `evidence/DE-3.1.3/README.md`, `evidence/DE-3.1.6/README.md` |  |
| AU-6(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.1.2/README.md`, `evidence/DE-3.1.3/README.md` |  |
| AU-6(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.1.3/README.md` |  |
| AU-6(6) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.10.3/README.md`, and `infra/identity/check_pacs.py` passed |  |
| AU-7 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.1.1/README.md`, `evidence/DE-3.1.5/README.md` |  |
| AU-7(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.1.1/README.md`, `evidence/DE-3.1.5/README.md` |  |
| AU-8 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.4.4/README.md`, and `infra/network/check_time.py` passed |  |
| AU-9 | S | The pilot of 2028-05-19 refused a delete and a retention change by the grid root account. See F02 on the open board conditions | `evidence/DE-3.3.1/README.md` |  |
| AU-9(2) | S | The archive sits on StorageGRID, a system apart from the indexers, with the CSSP copy beside it | `evidence/DE-3.3.1/README.md` |  |
| AU-9(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-4.16.1/README.md`, `evidence/AP-4.3.1/README.md`, `evidence/DA-1.3.2/README.md` |  |
| AU-9(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.3.2/README.md` |  |
| AU-10 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-3.3.6/README.md`, `evidence/RS-2.3.3/README.md`, `evidence/RS-2.3.4/2029.md` |  |
| AU-11 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.2.2/README.md`, `evidence/DE-3.2.4/2029.md`, and `infra/splunk/check.py` passed |  |
| AU-12 | OTS | The StorageGRID grid has run since 2028-05-19, and its audit source still reads waiting. No access to the log archive or the data lake zones is collected | `infra/splunk/sources.yaml` (object-store), `evidence/DE-3.3.1/delivery-storagegrid-pilot.md`, `evidence/DE-1.4.2/2030-01.md` | ASR-2030-03-F02 (new) |
| AU-12(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DE-3.1.2/README.md`, `evidence/DE-3.4.5/README.md` |  |
| AU-12(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/RS-2.2.2/README.md` |  |
| IA-1 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/GV-1.1.2/README.md`, `evidence/ID-5.1.1/README.md`, `evidence/ID-5.1.2/README.md` |  |
| IA-2 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.3.1/README.md`, `evidence/ID-1.3.2/README.md`, and `infra/identity/check_sso.py` passed |  |
| IA-2(1) | S | Shared with the 2030-Q2 privileged access cycle | `evidence/ID-2.1.1/README.md`, `evidence/ID-2.1.2/README.md`, `evidence/ID-2.1.4/README.md`, and `infra/identity/check_authentication.py` passed |  |
| IA-2(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.1/README.md`, `evidence/ID-2.1.2/README.md`, `evidence/ID-2.1.4/README.md`, and `infra/identity/check_authentication.py` passed |  |
| IA-2(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.4.2/README.md`, and `infra/identity/check_privileged.py` passed |  |
| IA-2(8) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.1/README.md`, and `infra/identity/check_authentication.py` passed |  |
| IA-2(12) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.1/README.md`, and `infra/identity/check_credentials.py` passed |  |
| IA-3 | OTS | The same open weakness as AC-3, since the share admits any host that reaches its endpoint | POAM-2029-001, `evidence/ID-3.7.2/README.md` | ASR-2030-01-F05, POAM-2029-001 |
| IA-4 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.3/README.md`, `evidence/ID-1.8.4/2030-Q2.md`, and `infra/identity/check_hygiene.py` passed |  |
| IA-4(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.4/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| IA-5 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-3.2.5/README.md`, `evidence/ID-1.5.4/2030-H1.md`, `evidence/ID-2.2.1/README.md`, and `infra/identity/check_secrets.py` passed |  |
| IA-5(1) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.5/README.md`, and `infra/identity/check_authentication.py` passed |  |
| IA-5(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.2.3/README.md`, `evidence/ID-2.2.4/README.md`, `evidence/ID-3.2.3/README.md`, and `infra/identity/check_credentials.py` passed |  |
| IA-5(6) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-4.19.1/README.md`, `evidence/AI-8.3.2/README.md`, `evidence/AP-2.1.5/README.md`, and `infra/identity/check_secrets.py` passed |  |
| IA-6 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.1.8/README.md`, and `infra/identity/check_authentication.py` passed |  |
| IA-7 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-3.4.3/README.md` |  |
| IA-8 | S | Accepted under POAM-2030-008 in SCA-2030-06 | `evidence/ID-1.2.1/README.md`, `evidence/ID-1.2.3/README.md`, and `infra/identity/check_external_trust.py` passed |  |
| IA-8(1) | S | Accepted under POAM-2030-008 in SCA-2030-06 | `evidence/ID-1.2.1/README.md`, `evidence/ID-1.2.2/README.md`, and `infra/identity/check_external_trust.py` passed |  |
| IA-8(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.2.1/README.md`, `evidence/ID-1.2.3/README.md`, and `infra/identity/check_federation.py` passed |  |
| IA-8(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.2.3/README.md`, and `infra/identity/check_federation.py` passed |  |
| IA-11 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-2.6.2/README.md`, `evidence/ID-2.6.5/README.md`, and `infra/identity/check_sessions.py` passed |  |
| IA-12 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.1/README.md`, `evidence/ID-1.1.2/README.md`, `evidence/ID-1.1.3/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| IA-12(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.2/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| IA-12(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.2/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| IA-12(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.1.7/README.md`, and `infra/identity/check_enrollment.py` passed |  |
| PE-2 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-1.10.1/README.md`, `evidence/ID-1.10.2/README.md`, `evidence/ID-1.10.4/2030-Q2.md`, and `infra/identity/check_pacs.py` passed |  |
| PE-3 | S | KESTREL's part is the identity link. The badge correlation is Phase 3 work and is not judged | `evidence/ID-1.10.1/README.md`, and `infra/identity/check_pacs.py` passed |  |
| PS-7 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.7.1/README.md`, `evidence/ID-4.7.2/README.md`, `evidence/ID-4.7.3/README.md`, and `infra/identity/check_vendor_support.py` passed |  |
| PT-1 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.1.1/README.md`, `evidence/CO-4.1.2/README.md`, `evidence/CO-4.1.4/2029.md` |  |
| PT-2 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-1.2.1/README.md`, `evidence/AI-1.2.3/README.md`, `evidence/CO-4.2.2/README.md` |  |
| PT-3 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-1.2.1/README.md`, `evidence/CO-4.2.2/README.md`, `evidence/CO-4.2.3/README.md` |  |
| PT-5 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.2.4/README.md` |  |
| PT-5(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.2.4/README.md` |  |
| PT-7 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.2.2/README.md` |  |
| PT-7(2) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/CO-4.1.1/README.md` |  |
## 4. year-1-sc-2029, Imogen Thrale

The 31 SC controls include the seven controls of the quarterly key tier, because the calendar places every implemented SC control in this cycle as well.

| Control | Determination | Basis | Evidence examined | Finding or item |
|---|---|---|---|---|
| SC-1 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-3.13.1/README.md`, `evidence/DA-3.13.2/README.md`, `evidence/GV-1.1.2/README.md` |  |
| SC-2 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/ID-4.2.1/README.md`, `evidence/ID-4.2.2/README.md`, `evidence/NE-2.13.3/README.md`, and `infra/identity/check_roles.py` passed |  |
| SC-3 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-5.3.4/README.md` |  |
| SC-4 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-4.1.2/README.md`, and `infra/crypto/check_confidential.py` passed |  |
| SC-5 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-8.2.1/README.md`, `evidence/AI-8.2.2/README.md`, `evidence/NE-2.5.2/README.md`, and `infra/network/check_ddos.py` passed |  |
| SC-7 | S | Shared with ASR-2030-01, with the segmentation check passing again | `evidence/NE-1.4.1/README.md`, `evidence/NE-1.4.3/README.md`, `evidence/NE-1.6.1/README.md`, and `infra/network/check_segments.py` passed |  |
| SC-7(3) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.4.1/README.md`, `evidence/NE-2.4.2/README.md`, `evidence/NE-2.4.3/README.md`, and `infra/network/check_access_point.py` passed |  |
| SC-7(4) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.1.1/README.md`, `evidence/NE-2.1.2/README.md`, `evidence/NE-2.1.3/README.md`, and `infra/network/check_ppsm.py` passed |  |
| SC-7(5) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-4.3.1/README.md`, `evidence/AI-4.3.2/README.md`, `evidence/AP-2.17.1/README.md`, and `infra/network/check_rulebase.py` passed |  |
| SC-7(7) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.7.7/README.md`, and `infra/network/check_remote_access.py` passed |  |
| SC-7(8) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.13.2/README.md`, `evidence/NE-2.4.7/README.md`, `evidence/NE-3.3.2/README.md`, and `infra/network/check_decryption.py` passed |  |
| SC-7(18) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.11.1/README.md`, and `infra/network/check_service_firewalls.py` passed |  |
| SC-7(21) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-3.11.1/README.md`, `evidence/DA-3.11.2/README.md`, `evidence/NE-1.4.2/README.md`, and `infra/network/check_segments.py` passed |  |
| SC-7(24) | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-1.5.3/README.md`, and `infra/crypto/check_label_encryption.py` passed |  |
| SC-8 | S | Shared with the 2030-Q2 key cycle | `evidence/DA-2.2.2/README.md`, `evidence/DA-2.2.3/README.md`, `evidence/DA-2.3.1/README.md`, and `infra/crypto/check_tls.py` passed |  |
| SC-8(1) | OTS, revised | The RHEL 9 SSH client and server lists fail four CAT I rules, with no deviation for the client and no AO acceptance for the server | POAM-2030-033, POAM-2030-036, `evidence/DI-3.1.2/dc-rfs-01-rhel9-stig.cklb` | POAM-2030-033, POAM-2030-036. Revises the 2030-Q2 result |
| SC-10 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-2.7.9/README.md`, and `infra/network/check_remote_access.py` passed |  |
| SC-12 | S | Shared with the 2030-Q2 key cycle, with the key tier review of 2030-04-08 | `evidence/DA-2.5.1/2030.md`, `evidence/DA-2.5.2/2030.md`, `evidence/DA-3.3.1/README.md`, and `infra/crypto/check_transition.py` passed |  |
| SC-12(1) | S | Shared with the 2030-Q2 key cycle | `evidence/DA-3.5.4/2029.md` |  |
| SC-13 | OTS, revised | The same CAT I results as SC-8(1). The KMP review of 2030-02-26 also left thirteen inventory mitigations open | POAM-2030-033, POAM-2030-036, `evidence/DA-3.13.3/2030.md` | POAM-2030-033, POAM-2030-036. Revises the 2030-Q2 result |
| SC-15 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-5.1.4/README.md` |  |
| SC-17 | S | Shared with the 2030-Q2 key cycle | `evidence/DA-3.7.1/README.md`, `evidence/DA-3.7.2/README.md`, `evidence/DA-3.8.1/README.md`, and `infra/identity/check_credentials.py` passed |  |
| SC-18 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-5.1.1/README.md`, `evidence/DI-5.1.3/README.md` |  |
| SC-20 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-3.3.3/README.md`, and `infra/network/check_dns.py` passed |  |
| SC-21 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-3.3.4/README.md`, and `infra/network/check_dns.py` passed |  |
| SC-22 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/NE-3.3.1/README.md`, `evidence/NE-3.4.3/README.md`, and `infra/network/check_dns.py` passed |  |
| SC-23 | OTS | Session cookies in seven applications are not bound to the device, as in 2030-Q2 | POAM-2029-002, POAM-2030-027 | ASR-2030-01-F04 |
| SC-24 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DI-3.1.5/README.md` |  |
| SC-28 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/DA-2.4.1/README.md`, `evidence/DA-2.4.3/README.md`, and `infra/crypto/check_label_encryption.py` passed |  |
| SC-28(1) | OTS | RHEL 9 guest partitions are unencrypted under a deviation the AO has not accepted. The security workspace stays under Microsoft-managed keys with no decision since 2028-01-14 | POAM-2030-035, `tools/github/wiki/Key-Management-Plan.md` Section 2, `infra/crypto/keys/cmk-register.yaml` | POAM-2030-035, ASR-2030-03-F03 (new) |
| SC-39 | S | The record shows the setting or event, and no open item or contrary record bears on it | `evidence/AI-3.1.1/README.md`, `evidence/AI-4.1.1/README.md`, `evidence/AI-7.3.1/README.md`, and `infra/identity/check_workloads.py` passed |  |
## 5. Results That Rest on Tracked Weaknesses, and the 2030-Q2 Revisions

Eight Other Than Satisfied results rest on weaknesses the POA&M already carries. Each item should cite this record as a further source. Only SC-28(1) also carries a new finding, F03, for a separate weakness.

| Control | Cycle | Item | Item due |
|---|---|---|---|
| AC-3, IA-3 | year-1-2029 | POAM-2029-001 | 2030-10-31 |
| AC-6 | year-1-2029 | POAM-2030-029, POAM-2030-032 | 2030-07-31, 2030-09-30 |
| AC-6(5) | year-1-2029 | POAM-2030-032 | 2030-09-30 |
| SC-8(1), SC-13 | year-1-sc-2029 | POAM-2030-033, POAM-2030-036 | 2030-08-31, 2030-09-30 |
| SC-23 | year-1-sc-2029 | POAM-2029-002, POAM-2030-027 | 2030-09-30 |
| SC-28(1) | year-1-sc-2029 | POAM-2030-035, with new finding F03 | 2030-09-30 |

**The 2030-Q2 revisions.** SCA-2030-06 found AC-6(5), SC-8(1), and SC-13 Satisfied on 2030-06-30. That was wrong on the record as it then stood. POAM-2030-032 had opened on 2030-05-31 against both AC-6 and AC-6(5). POAM-2030-033 opened on 2030-06-29 against SC-8(1) and SC-13 on a CAT I result, and POAM-2030-036 opened on 2030-06-30 on three more.

The branch therefore revises all three 2030-Q2 determinations to Other Than Satisfied, effective on this record's date. The privileged access cycle now stands at five Satisfied and one Other Than Satisfied. The key cycle now stands at four Satisfied and three Other Than Satisfied. The 2030-Q2 deliveries still count as delivered on 2030-06-30, so POAM-2030-010's third milestone stays met.

## 6. New Findings

### ASR-2030-03-F01: The monthly vendor access review has no cycle record

| Field | Value |
|---|---|
| Controls | AC-2 |
| Severity | Low |
| Basis | A gap the program's own records admit |
| Owner | Fleet Operations, as vendor sponsor, with IT Operations |
| Recommended route | New POA&M item |
| Due | 2030-09-30 |

**Weakness.** The vendor access package runs a monthly review in which each vendor account's sponsor re-attests it (`evidence/ID-1.2.6/README.md`, `infra/identity/external-trust.yaml`). The record was built on 2028-01-29 and holds no cycle since. The completeness report lists it as the one stale record, and the SCTM's AC-2 row says it has not completed a cycle.

The quarterly external party reviews do run on time (`infra/identity/access-reviews/external-parties-2030-Q2.yaml`). However, the 2030-Q2 instance lists only a CSSP analyst, so it does not show the vendor accounts were reviewed. The 30-day account cap limits the risk, which is why the branch rates this Low.

**Recommended corrective action.** File a dated record of each monthly review from 2029-07-01, drawn from the access review history, or a dated statement for each month that no vendor account existed. Then file the July and August 2030 reviews as they run.

### ASR-2030-03-F02: The StorageGRID audit is not collected, and its records disagree on whether the grid is built

| Field | Value |
|---|---|
| Controls | AU-12, with AU-9 affected by the open conditions |
| Severity | Medium |
| Basis | Records that contradict each other, and a gap the program's own records admit |
| Owner | Security Team, Logging Administrators, with the Platform Team |
| Recommended route | New POA&M item |
| Due | 2030-08-31 |

**Weakness.** The supplier installed the grid at the data center on 2028-05-19, and it holds the security log archive (`evidence/DE-3.3.1/delivery-storagegrid-pilot.md`). The data lake zones run on the same grid, under their own activities. However, the object store source in `infra/splunk/sources.yaml` still reads "Waits on StorageGRID", and `infra/splunk/check.py` lists it among seven sources waiting.

So no record of access to the archive or the data lake objects reaches Splunk. The January hunt said so plainly, since it skipped the object store for that reason (`evidence/DE-1.4.2/2030-01.md`). The other six waiting sources belong to Phase 3 components and are not part of this finding.

The open board conditions add a contradiction to this gap. Conditions 2, 52, and 79 in `tools/github/wiki/Open-Board-Conditions.md` stay due "within 30 days of the StorageGRID grid being built". Condition 52 asks for confirmation of the log bucket's retention and write-only grant, which the 2028 pilot already tested. The records cannot all be right about whether the grid is built.

**Recommended corrective action.** Connect the object store source and file a dated record of StorageGRID audit events in Splunk. Record the grid at the data center as built in the board conditions, and close or re-date conditions 2, 52, and 79 against it. The alternate site's grid should then carry a trigger of its own.

### ASR-2030-03-F03: The security workspace keys have waited 30 months for a board decision

| Field | Value |
|---|---|
| Controls | SC-28(1) |
| Severity | Low |
| Basis | A missed decision the program's own records admit |
| Owner | Platform Team, Tier 0 administrators, with the ISSM |
| Recommended route | New POA&M item, or a recorded exemption with its reasoning |
| Due | 2030-10-31 |

**Weakness.** The Log Analytics workspace holds every cloud security log under Microsoft-managed keys. KMP Section 2 has carried this as an open item for the board since version 0.12 of 2028-01-14 (`tools/github/wiki/Key-Management-Plan.md`). No decision, exemption, POA&M item, or risk acceptance appears in the decision log, `tools/poam/poam.yaml`, or `tools/risk/acceptances.yaml`.

The SCTM's SC-28(1) row names the workspace as the one exception, so the program knows of it. The branch rates it Low because Splunk, under KESTREL's keys, holds the record copy of these logs.

**Recommended corrective action.** Have the board decide between a dedicated cluster under a `security-workspace` key and a recorded exemption. Record the decision in the KMP and the key register, or open a POA&M item that carries it to a date.

## 7. ASR-2030-02-F01: What the Branch Must See to Retire It

The branch does not retire ASR-2030-02-F01 in this record. The program reopened POAM-2030-028 and filed its correction on 2030-06-30 (`evidence/CO-2.2.3/poam-2030-028-verification-correction.md`). That correction answers the third part of F01, since the item's weakness now names the unsupported closures first. The other two parts wait on milestone 3, due 2030-07-15, which falls after the records this delivery reads.

The branch will retire F01 when the program shows all of the following.

| Term | What the branch must see |
|---|---|
| 1. One account | A single dated record from the C14 re-verification, filed by 2030-07-15, that names who re-verified POAM-2030-004 and POAM-2030-011 and the date each did it |
| 2. Dated at the time | Each ISSO's own re-verification record, dated on the day she did the work, which the single account cites |
| 3. Superseded records | A dated supersession line on `evidence/GV-5.7.3/c11-item-5-restore-reverification.md` and `evidence/CO-2.2.3/poam-2030-028-verification.md`, each otherwise kept as written |
| 4. Independent confirmation | Tomás Herrera's dated confirmation of the closure, stating that he verified neither POAM-2030-004 nor POAM-2030-011 |
| 5. The register agrees | POAM-2030-028's milestones in `tools/poam/poam.yaml` match the single account, and `tools/poam/check.py` passes |
| 6. The second closure | POAM-2030-011's re-verification records its reopening under ASR-2030-01-F13, Revision 1, rather than a closure that stands |

The branch will read the records within ten working days after the ISSM sends their paths. If milestone 3 slips past 2030-07-15, the ISSM should send the branch a revised date before then.

## 8. The 2030-Q3 Cycles

Both quarterly cycles opened on 2030-07-01 and are due on 2030-09-30. The branch holds each inside the quarter, and the terms in SCA-2030-06 still apply.

| Cycle | Assessor | Evidence request to the ISSM | Fieldwork | Live element | Delivery |
|---|---|---|---|---|---|
| quarterly-privileged-2030-Q3 | Anselm Varga (notional) | By 2030-08-21 | 2030-09-01 to 2030-09-12 | Break-glass observation on 2030-09-10, booked through the ISSM by 2030-08-27 | 2030-09-24 |
| quarterly-keys-2030-Q3 | Imogen Thrale (notional) | By 2030-08-28 | 2030-09-08 to 2030-09-19 | Retry of the TPF-2030-001 cookie replay on each application whose measure is applied by 2030-09-15 | 2030-09-26 |

The key cycle will also ask for the CNSA 2.0 status, under observation O-3 of SCA-2030-06. PQC-2 was due 2030-06-30, and the KMP review of 2030-02-26 already called it at risk (`evidence/DA-3.13.3/2030.md`). The cycle will read POAM-2030-033 and POAM-2030-036 at their milestones of 2030-07-31 and 2030-08-31.

The privileged access cycle will read POAM-2030-032 and the route check under POAM-2030-029, due 2030-07-31. If either assessor cannot hold these dates, the branch will tell the ISSM by 2030-08-31.

## 9. The Branch's Own Misses

1. The 2030-Q2 determinations of 2030-06-30 missed three open POA&M items on AC-6(5), SC-8(1), and SC-13, as Section 5 states. The branch read the operating records but did not check the POA&M against them on the day.
2. The year 1 family cycles are 24 days late against the calendar. The branch delivers them on the committed date and reported the shortfall on 2030-06-30.

## 10. Observations

| ID | Observation |
|---|---|
| O-1 | The SCTM marks AC-3, IA-3, AC-6, AC-6(5), SC-23, and SC-28(1) Implemented while open POA&M items hold each Other Than Satisfied. The status rule in the SCTM's How to Read Each Row does not consider open items. A reader comparing the two should not take Implemented for a determination |
| O-2 | The SCTM marks AU-1 Partially implemented because DE-2.1.6 has no cycle record. The CMP annual reviews under DI-6.1.3 in 2029 and 2030 read Section 15, so the program could link them. SC-8(1) and SC-13 carry similar flags on annual reviews the KMP review under DA-3.13.3 performs |
| O-3 | The branch ran `tools/evidence/completeness.py` for both cycles on 2030-07-14 and it completed. The program may send that output to the inspection team under CRI-2030-014-F04 |

## 11. What This Record Does Not Decide

This record closes no POA&M item, and it opens none. The program enters each new finding and each revised determination in its own registers. The year-2-2030 cycle under Rafaela Duquesne (notional) is not affected by this record. Tern Point Security Testing answers separately for its own engagements.
