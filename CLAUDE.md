# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this repository is

KESTREL is a notional program that shows the SABER applied, from categorization to a System Security Plan and then into the build itself. The SABER lives in a separate repository, `security-framework`, and KESTREL is aligned to its `v2.0` branch, which collects methodology lessons KESTREL teaches. That branch is never merged to main until KESTREL is finished.

GitHub stands in for the program's self-hosted tools: the project board for Jira, the wiki for Confluence, Pages for the document portal. The README's "Where things live" table is the map.

## Layout

| Path | What it holds | How it changes |
|---|---|---|
| `docs/` | System description, CCSD, SADD, SIP, SCTM, SSP | The SADD, SIP, SCTM, and SSP are **generated**. Edit their sources under `tools/`, then rebuild. |
| `tools/sadd/` | SADD builder, with design intents in `intent/<OUTCOME>.md` | `python tools/sadd/build.py` |
| `tools/sip/` | SIP builder. `selections.py` holds tool selections, tailoring, phases, and dependencies, and `catalog.py` names the products. Writes `docs/04-sip/dependencies.json`. | `python tools/sip/build.py` |
| `tools/sctm/` | SCTM builder, with control dispositions and the evidence map | `python tools/sctm/build.py` |
| `tools/ssp/` | SSP builder. Capability narratives in `narrative/<CAP>.md`, RACI in `raci.md`, board snapshot in `status.json`. Also writes the OSCAL SSP. | `python tools/ssp/build.py` |
| `tools/github/` | Board and issue loader (`issues.py`), recurring cycle issues (`recurring.py`), and the wiki page sources in `wiki/` | See below |
| `tools/site/` | The Pages site: homepage, dependency graph, landing zone console, STIG checklist viewer | Built by the Pages workflow. Locally: `python tools/site/build.py <outdir>` |
| `infra/` | Real infrastructure code: OpenTofu landing zone and identity, Azure Policy, OPA plan rules, Ansible hardening and directory roles, the FIPS module inventory | Checked by the Validate infrastructure workflow |
| `evidence/<FA>/<CAP>/<OUTCOME>/<ACTIVITY>/` | One record per completed activity, as `README.md`, plus any real artifacts. Folders carry full IDs (`evidence/RK/RK-1/RK-1.5/RK-1.5.3/`), and code builds the path with `tools/evidence/paths.py` | See Phase work below |
| `tools/clock.json` | The demo clock, and the pace set at the last re-baseline | Advance it only to the date `tools/github/pace.py next N` gives |

Never edit the wiki directly. The Wiki sync workflow publishes `tools/github/wiki/` on every push to main.

## Build order and checks

After changing selections, intents, narratives, or evidence, rebuild in this order: SIP, SADD, SCTM, SSP. Then validate the OSCAL SSP with `tools/oscal/validate.py` against `tools/oscal/oscal_ssp_schema.json`. The SIP build must report every dependency scheduled in order.

The board commands need the GitHub CLI on `PATH` (on Windows, `export PATH="$PATH:/c/Program Files/GitHub CLI"`):

- `python tools/github/issues.py apply <FOCUS-AREA-CODE>` loads or updates a focus area's issues.
- `python tools/github/issues.py progress <Status> <KEYS...> --as-of <DATE>` moves items and records it in `tools/github/progress.json`, which later `apply` runs respect.
- `python tools/github/issues.py status` writes the board snapshot to `tools/ssp/status.json`, which the SSP, SCTM, and homepage read.
- `python tools/github/recurring.py` creates one issue per cycle of a periodic control.

Infrastructure tool versions are pinned in `.github/workflows/validate.yml`: OpenTofu 1.10.10, OPA 1.4.2, ansible-core 2.18.3 with ansible-lint 25.1.3, Packer 1.16.3, kubeconform 0.6.7, Hadolint 2.14.0, and ShellCheck 0.11.0. Run them locally through their container images rather than installing them. Packer's full validate needs `ansible-playbook` on the path, a real key file, and the driver folders, so the Packer job creates throwaway ones.

## Phase work

Phase 1 runs from 2027-01-01 and is worked in small batches of stories. Each batch follows the same pattern:

1. **Build what can be real.** Code, policy, configuration, and documents that exist in this repository and pass its checks. A live tenant, signatures, and tool exports stay notional.
2. **Record decisions** in the Configuration Control Board decision log (`tools/github/wiki/Configuration-Control-Board-Decision-Log.md`). Entries are never edited after the meeting. A correction is a new entry.
3. **Write an evidence record** for each activity, at `evidence/<FA>/<CAP>/<OUTCOME>/<ACTIVITY>/README.md`. It carries a field table (status, as-of date, story, issue, performer, approver, controls supported), then What Was Done, Artifacts with each marked Real or Notional, and How It Was Verified. The "Controls supported" row feeds the SCTM's evidence map.
4. **Advance the demo clock** in `tools/clock.json` to the date `python tools/github/pace.py next N` gives for the batch's N activities, never further, and date evidence and approvals on it. The pace finishes the current phase on its last day, so the clock never outruns the work again, as it did when Phase 1's window ran out at 2027-09-30 (re-baselined under CCB-2027-019). Before moving the clock past a recurring cycle's due date, file that cycle's record and close it with `tools/github/recurring.py close`. `pace.py --check` runs in CI and fails on a clock ahead of the pace or a cycle past due without its record.
5. **Close the work on the board** with `issues.py progress Done`, closing the story once all its activities are Done, since the SSP marks an outcome Currently Does only when its story is Done. Then run `status`, rebuild the SCTM and SSP, and move the affected SSP narratives from future to present tense.
6. **Schedule periodic controls.** A periodic activity is Done once its procedure is in place and its first cycle is scheduled through `recurring.py`.
7. **Check the site.** Once a batch is finished, decide whether its work should appear on the Pages site, and report the decision either way. Something belongs on the site when it meets two criteria: (1) a reviewer would want to see it without browsing `infra/`, and (2) the site can build it from the repository's own files, so it stays current. Prefer extending an existing page, such as a new view in the landing zone console or the checklist viewer, over adding a card to the Tools section. A short file with a check, such as a quorum policy or a circuit design, stays in the repository, where the infra README indexes it. The progress section on the homepage picks up every batch's evidence on its own.

Fake data is produced only where it shows something useful, such as a real STIG scan or a decision log. Exports from systems that do not exist here are not fabricated.

## Writing style

All prose in this repository follows this style: documents, wiki pages, evidence records, site text, commit messages, and code comments. It comes from the maintainer's own analytical writing, adapted for program documentation. The structure and voice carry over, while persuasive framing does not.

### Structure and voice

**Lead with the claim, then support it.** A paragraph opens with a topic sentence that states its point plainly. The sentences after it give the evidence, such as a configuration value, a test result, a decision, or a source. Where a paragraph builds to a conclusion, the last sentence draws it, often opening with "Thus," "As a result," or "In the end."

**Signpost the structure.** A section that covers several items says so up front and then walks through them in order: "This check has three conditions. First, ... Second, ... Third, ..." A long section ends with a short wrap-up that ties the items together.

**Define terms and criteria explicitly.** State exactly when something counts: "An activity is Done when (1) its output is built, (2) its approver has accepted it, and (3) its evidence record is filed." Inline numbered criteria suit conditions, gates, and classification rules. Say what a definition includes and what it leaves out.

**Weigh both sides, then decide.** Present a trade-off as "On one hand, ... On the other hand, ..." or "While X, Y," then state the decision and the reason for it. Never leave a trade-off open without a conclusion.

**State limitations plainly.** After a conclusion, name its weak points in their own paragraph. Vary how that paragraph opens across neighboring sections, using "Having said that," "However," "Nevertheless," "Even so," or a plain statement of the gap, so no opener becomes a formula. Say what the limitation could change and what would resolve it. Record only a residual risk the design actually has, and do not invent a remedy no document commits to.

**Calibrate certainty to the evidence.** Be definite when the evidence is definite ("The scan shows", "The role applies"). Use "likely," "might," or "appears to" only where the evidence is genuinely mixed, and say why.

**Use transitions at the start of sentences, followed by a comma.** The usual set is: However, Additionally, Specifically, For example, Furthermore, Thus, Therefore, Ultimately, Nevertheless, Having said that, In the end, In other words. "Namely" and "specifically" introduce the exact items after a general statement.

**Write medium-length sentences.** Aim for about 20 words, within a range of about 10 to 35, and four to six sentences per paragraph. When a sentence reads awkwardly, cut words before adding them. Subordinate clauses often come first: "Because the cache is shared, ...", "While the API accepts the field, ...".

**Cite the source in parentheses** after the claim it supports: "(NIST SP 800-53 AC-6)", "(DoDI 8510.01)", "(see the AMP, Section 1)". Cite NIST control IDs bare, without their titles, both inline and in parentheses.

**Allow a candid judgment** in analysis and review records, such as Security Impact Analyses, findings, and Configuration Control Board rationale. When something is wrong, say so directly and concretely, then give the reason. Candid judgment does not belong in SSP narratives.

### What to leave out

- No persuasive framing: no "this document argues," rhetorical questions, or literature-review chains. State findings and decisions directly.
- No contractions, exclamation marks, or semicolons. Split a semicolon sentence into two, or join the halves with "while," "whereas," or "and."
- No em dashes or " -- " asides. Use a comma, parentheses, or a new sentence, and a colon to introduce a definition or a list.
- No first person in documentation. Name KESTREL, the program, the owning team, or "this document." First person is acceptable only in commit messages and review notes.
- No filler intensifiers ("crucial," "robust," "seamless," "leverage," "delve," "simply," "exactly," "deliberately"). Terms of art, such as robust aggregation, are not filler.
- No bold-label lead-ins on every paragraph. Bold is for terms being defined and for list items that name a thing.

### Document-specific rules

- **SSP narratives** (`tools/ssp/narrative/`) describe how security is implemented. Lead with what KESTREL does, keep transitions that carry logic, and use future tense for planned work. Narratives describe and disclose. They never close with a summary verdict on the design's adequacy, since that judgment belongs to the SCA and the AO. For the same reason, name a compensating control without calling it sufficient, avoiding verbs such as "bounds" or "covers" that claim it contains the risk. The guide's rule to draw a conclusion applies here only to a specific decision, such as a trade-off, and otherwise to analysis records. Avoid free relatives as subjects ("whoever controls..."), maxims, idioms, and rhetorical setups.
- **SADD intents** (`tools/sadd/intent/`) stay tool-agnostic. State the rule for a whole class of component wherever KESTREL could grow (agents, models, applications, mission teams, partner nations), then name today's instances as examples. Products belong in the SIP, and the governing plans name the products the SIP selects.
- **Pages** use KESTREL's own styling. They must not imitate the Azure portal or any other vendor's interface.

### Code comments

Comments follow the same voice but are shorter. A comment explains why the code does what it does, in its current form. Specifically:

- State the decision and the reason for it, and cite the activity it implements where one applies (`# ID-1.3.2`). Leave history (what was tried, what was removed) to the commit messages.
- Keep a comment in proportion to the code. One or two sentences usually suffice, and a block longer than about eight lines belongs in a README, with the comment pointing to it.
- Do not restate what the code plainly says.

### What not to rewrite

- Text quoted from an external source stays identical to it: control statements, DISA STIG rule text, requirement text, and other tools' error messages.
- SABER outcome and activity titles, which the builders match on.
- Identifiers and keys that code, configuration, or tests match on, such as field names, map keys, IDs, and enum values.
- Fixed formats that tools or readers depend on, such as evidence record field tables, decision log columns, and issue templates. The wording inside them follows this guide.
- Third-party text the program has not changed, legal notices, and licenses.

## Tool choices to keep consistent

- Threat modeling uses the custom Threagile image, with its methodology from the `threat-modeling-2` repository, not OWASP Threat Dragon. Findings keep their Threagile severity in the model and are re-scored under NIST SP 800-30 when entered in the risk register.
- STIG reviews are held in STIG Manager. Checklists exported from it as CKLB files go under `evidence/` and appear on the site's checklist viewer.
- Infrastructure code is OpenTofu with client-side state encryption, not Terraform.
- Every cloud virtual machine and node pool runs on Azure Dedicated Host in its own subscription, since Microsoft's IL5 guidance requires it in the US Gov regions (CCB-2027-015). KESTREL does not rely on isolated VM sizes for it. Packer's `azure-arm` builder cannot place its build VM on a dedicated host, so server images are built on premises with the QEMU builder. The VDI image, which can only be built in Azure, is built by `infra/images/vdi/build-vdi-image.sh` on the VDI spoke's dedicated hosts and hardened through Run Command (CCB-2027-016).

## Working agreements

- Commit only when asked or when the user has approved the work. Commit messages end with the Co-Authored-By line.
- When a review turns up problems, report them and ask before applying fixes.
- Changes to the SABER's methodology go to the `security-framework` repository's `v2.0` branch, recorded in its changelog with the KESTREL lesson behind them.

## Deferred ideas

- A directory tab in the landing zone console, drawing the OU tree and administrative units from the code. It waits until more identity infrastructure exists, such as PIM and conditional access.
- An "In operation" saved view on the board, for Done items whose ConMon Activity is not One-Time. The API cannot create views, so it is added in the browser.
- Have the STIG Manager importer send a result engine, so imported reviews do not show as Manual.

## Notes for Claude sessions

- On Windows, the shell tool can collapse backslashes in heredocs and inline commands. Write scripts to files, or use the Edit tool, for anything with regex escapes.
- Some files use CRLF line endings. Normalize line endings before multi-line matching.
