---
title: Application Backlog
format: system/application-backlog
format_version: 5
created: 2026-10-22
created_by: springer@1to100.com
updated: 2026-12-23
updated_by: springer@1to100.com
---

# APP-0001
## Title
Owner-scoped backlog: Kind and Owner on every item, and process-backlog shows only the operator's open items

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Make the application backlog multi-operator. Every backlog item carries a required Kind and a required Owner, and `process-backlog` by default triages only the open items the operator owns, listing other users' open items in one line by owner and heading. The operator can still name other headings to bring them into the run. Source: the maintenance application's backlog format (version 5) and its APP-0055.

### Problem and Trigger
Backlog rows are anonymous, so `process-backlog` puts every open item in its triage whoever raised it, and an operator is asked to decide items that belong to someone else. The template's backlog format (version 3) has the typed request and the interview-based `add-to-backlog` but no Kind and no Owner. It affects every operator who runs `process-backlog` on a backlog with more than one user.

### Desired Outcome
Every item has a Kind from a vocabulary in the format and an Owner that is never `None`. An open item (`Proposed`, `Ready`, or `In Progress`) is owned by an `Active` user in `system/users.md`; a check warns when its owner is later `Retired`, and the item is reassigned on the operator's word. A closed item keeps its owner. `process-backlog` puts in scope only the operator's open items by default and names the others in one line. Someone checks it by running `process-backlog` as one user and seeing only their items.

### In Scope
- `Kind` and `Owner` sections in the backlog format, with the Kind vocabulary.
- `add-to-backlog` recording Kind and Owner.
- `process-backlog` scoping by Owner.
- `scripts/check.py` checks for both fields and for an Active owner on an open item.
- Migrating the existing rows.

### Out of Scope
- Reassignment tooling beyond the operator's word.
- Team or role ownership of an item.

### Mechanisms and Records Affected
`formats/system/application-backlog.md` (version bump), `.agents/skills/add-to-backlog/SKILL.md`, `.agents/skills/process-backlog/SKILL.md`, `scripts/check.py` and its tests, `scripts/README.md`, and every existing row in `system/application-backlog.md`, which needs a Kind and an Owner.

### Constraints
An item's owner is a user in `system/users.md`, and `created_by` and `updated_by` stay the human operator's email. Rows are never deleted or renumbered.

### Why Held
The backlog has one active operator today. It becomes urgent when a second operator starts adding or triaging items.

### Open Points
None

## Refined Requirement
Every backlog item has a required Kind (Feature, Bug, Chore, or Docs) and a required Owner email, never None. An open item is owned by an Active user in system/users.md, enforced when that file holds users, and a Retired owner of an open item warns. process-backlog triages only the operator's open items by default and names the others in one line. The format moves to version 4 and all existing rows are migrated.

## Acceptance Criteria
- Every row has a valid Kind and an Owner email.
- A bad Kind or an Owner of None fails check.py.
- An open item whose owner is not a user fails, and a Retired owner warns, once users exist.
- process-backlog scopes by Owner.
- check.py and the tests pass.

## Plan
1. Format version 4 with Kind and Owner. 2. check.py lint_backlog. 3. Migrate rows. 4. add-to-backlog and process-backlog skills. 5. Tests.

## Dependencies
None

## Resolution
Implemented in `formats/system/application-backlog.md`, `scripts/check.py`, `scripts/tests/test_check.py`, `.agents/skills/add-to-backlog/SKILL.md`, `.agents/skills/process-backlog/SKILL.md`, and every row of `system/application-backlog.md`. The Active-owner rule is enforced only once `system/users.md` holds users, because it is empty today. Review added Kind and Owner to the add-to-backlog interview.

# APP-0002
## Title
Skill governance: role-bound skills, a Process Skill and Stage Skill per process, and a no-duplicate gate

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Add repository-wide skill governance so the set of skills stays small, is bound to roles, and maps onto processes. Every skill declares the roles that can use it. A process names one master Process Skill that tracks progress across operators, and each stage names one Stage Skill. A new skill must not repeat an existing one: the preference is to add a mode to the existing skill. The rules are applied to the current skills too. Source: the maintenance application's APP-0083, with the existing-skill review from its APP-0085.

### Problem and Trigger
Skills are bound to roles only indirectly, through each stage's `#### Owner` and its free-list `#### Implementing Skills`, so a role's skills cannot be read from one place. Nothing stops a new skill from repeating an existing one, and no skill tracks a process run's progress across operators, which `whats-next` does for in-flight items only. It affects every role that needs to know which skills to use, and every author adding a skill.

### Desired Outcome
Every skill's front matter has a required `roles:` list of `Active` role slugs, and `scripts/check.py` errors when it is missing, empty, unknown, or `Retired`, and warns when a skill implements a stage and none of the stage's owners is in its roles. A process may name one `## Process Skill`, and each stage names exactly one `#### Stage Skill` (or `Manual (Gap)`) in place of the deprecated `#### Implementing Skills`, which `check.py` accepts with a warning. A Process Skill has modes `open`, `resume`, and `status` and a `## Progress Record` naming where progress is kept and, per run, the current stage, last operator, last action date, next step, and terminal path. A new skill goes through a fresh-context overlap review, and is created only when the operator confirms none fits. Someone checks it by deleting `roles` from a skill, or `## Progress Record` from a Process Skill, and seeing `check.py` fail.

### In Scope
- The `roles` key and its checks.
- `## Process Skill` and `#### Stage Skill` in the process format, and the deprecation of `#### Implementing Skills`.
- The Process Skill contract and the uniqueness rule in `.agents/skills/AGENTS.md`.
- The overlap review in `improve-process`, `upgrade-app`, `setup-application`, and `add-to-backlog`.
- `improve-process` converting a touched process's stages.
- Applying the rules to the current template skills, merging where they overlap, and deciding what `whats-next` becomes once a process has a Process Skill.

### Out of Scope
- Role guides (replaced by the `my-skills` item).
- Adding or retiring roles.
- Authoring domain processes the template does not ship.

### Mechanisms and Records Affected
`formats/system/process.md` (version bump), `formats/system/user-roles.md`, `.agents/skills/AGENTS.md` and `README.md`, every `.agents/skills/*/SKILL.md`, `.agents/skills/improve-process`, `upgrade-app`, `setup-application`, `add-to-backlog`, `whats-next`, `scripts/check.py` and `setup-scripts.py` with their tests.

### Constraints
Roles stay in `system/user-roles.md` and list no skills. `#### Owner` stays on every stage. A skill still does not widen its process.

### Why Held
The template has about fifteen skills today, so the set is still easy to hold; it becomes urgent as the operator adds domain skills and processes.

### Open Points
None

## Refined Requirement
Every skill declares the Active roles that can use it in a roles front-matter key, checked by check.py. A stage names exactly one Stage Skill (the old Implementing Skills is accepted with a warning), and a process may name one Process Skill with open, resume, and status modes and a Progress Record. A new skill needs an overlap review and the operator's confirmation that no existing skill fits. whats-next is kept as the cross-process due-for-me list. Roles no longer list skills: the user-roles format moves to version 3 without a Skills section, because the skill is the single source of the binding.

## Acceptance Criteria
- Removing roles from a skill, or Progress Record from a Process Skill, makes check.py fail.
- An unknown or Retired role in roles fails.
- A skill that implements a stage whose owners are not in its roles warns.
- A stage naming two skills fails; Implementing Skills warns.
- The overlap review is in improve-process, upgrade-app, setup-application, and add-to-backlog.
- check.py and the tests pass.

## Plan
1. Process format version 4 and user-roles format version 3. 2. check.py roles, Stage Skill, and Process Skill checks. 3. roles on every skill; skills AGENTS.md rules; overlap-review bullets. 4. Migrate roles data and stale references. 5. Tests.

## Dependencies
None

## Resolution
Implemented in `formats/system/process.md`, `formats/system/user-roles.md`, `system/user-roles.md`, `scripts/check.py`, `scripts/tests/test_check.py`, every `.agents/skills/*/SKILL.md`, `.agents/skills/AGENTS.md`, `process/README.md`, `process/AGENTS.md`, and related docs. The Skills section was removed from roles. Review fixed stale references in setup-user, train-me, and the user-roles purpose.

# APP-0003
## Title
my-skills skill and a required skill summary

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Add a read-only skill, `my-skills`, that shows a user the skills their role can use, grouped by process, with each process's Process Skill marked as the place to start. Every skill carries a one-sentence summary. Source: the maintenance application's APP-0084.

### Problem and Trigger
A user cannot quickly see which skills their role can use. `.agents/skills/README.md` is an inventory, and `train-me` builds a long interactive curriculum. It affects every user, most of all one who has just been assigned a role.

### Desired Outcome
`my-skills` with no argument finds the operator's primary role by their email in `system/users.md` and lists every skill whose `roles` includes it, grouped by process, skills that serve every role first, each with its summary. `my-skills <role-slug>` and `my-skills all` show a role or every Active role. Every skill has a front-matter `summary:` of one sentence and at most 25 words, and `scripts/check.py` errors when it is missing, empty, or over 25 words. The run leaves the working tree unchanged.

### In Scope
- The `my-skills` skill.
- The required `summary` key and its check.
- A `summary` on every current skill.

### Out of Scope
- Role guides.
- Any change to which roles a skill serves.

### Mechanisms and Records Affected
A new `.agents/skills/my-skills/SKILL.md`, `.agents/skills/AGENTS.md` and `README.md`, every current skill's front matter, and `scripts/check.py` with its tests.

### Constraints
The skill is read-only and writes no governed file. It reads `system/users.md` and `system/user-roles.md` only.

### Why Held
It depends on the `roles` key and the Process Skill mapping. It becomes urgent when the skill list is longer than a user can scan.

### Open Points
None

## Refined Requirement
A read-only my-skills skill lists the skills a role can use, grouped by process with each Process Skill marked as the place to start. With no argument it uses the invoker's primary role; a role slug or all selects others. Every skill carries a front-matter summary of at most 25 words, enforced by check.py.

## Acceptance Criteria
- my-skills lists skills whose roles include the chosen role, grouped by process, and leaves the working tree unchanged.
- A skill with a missing, empty, or over-25-word summary fails check.py.
- Every current skill has a summary.
- check.py and the tests pass.

## Plan
1. New .agents/skills/my-skills/SKILL.md and README row. 2. summary key rule in .agents/skills/AGENTS.md. 3. check.py summary check. 4. Summary on every skill. 5. Tests.

## Dependencies
- APP-0002

## Resolution
Implemented in `.agents/skills/my-skills/SKILL.md`, `.agents/skills/README.md`, `.agents/skills/AGENTS.md`, every `.agents/skills/*/SKILL.md`, `scripts/check.py`, and `scripts/tests/test_check.py`. Independent review found no misses.

# APP-0004
## Title
Skill naming rule: one verb-object convention, checked

## Kind
Chore

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Standardize skill names so they are descriptive and clear: `<verb>-<object>` in kebab-case, 2 to 4 words, the verb from a fixed list, never a metaphor, a person's name, or a vendor name. `scripts/check.py` warns on a non-conforming name and every current non-conforming skill is renamed. Source: the maintenance application's APP-0089.

### Problem and Trigger
No naming rule governs skills, so names drift into metaphors, nouns with no verb, and confusing pairs. It affects every user who has to guess what a skill does from its name.

### Desired Outcome
`.agents/skills/AGENTS.md` states the naming rule and the verb list. `scripts/check.py` warns when a name's first word is not on the list. The overlap review that runs before a new skill is added also checks the proposed name. Every non-conforming current skill is renamed with every reference outside history updated and no alias kept, apart from a short exempt list for skills that must keep their names. Someone checks it by running `check.py` and seeing no naming warning.

### In Scope
- The rule and verb list.
- The `check.py` warning and its tests.
- Renaming the current skills and updating references, including `.claude/skills` links.

### Out of Scope
- Changing what any skill does.
- Aliases for the old names.

### Mechanisms and Records Affected
`.agents/skills/AGENTS.md` and `README.md`, the skills being renamed, every file that references them, `scripts/check.py` and `setup-scripts.py` with their tests, and the overlap review in `improve-process`, `upgrade-app`, and `setup-application`.

### Constraints
A renamed skill's history rows are not reworded. Skill folder names equal the `name` front-matter key.

### Why Held
It depends on the skill governance item, whose overlap review it extends. It becomes urgent when the skill count grows.

### Open Points
None

## Refined Requirement
Skill names are <verb>-<object> in kebab-case, 2 to 4 words, with the verb from the list add, find, improve, list, process, remove, report, review, setup, train, update, upgrade. check.py warns on a non-conforming name, and the overlap review checks a proposed name. Three non-conforming skills are renamed with no alias and no exemptions: whats-next to find-next-steps, client-status to report-client-status, my-skills to list-my-skills.

## Acceptance Criteria
- .agents/skills/AGENTS.md states the rule and verb list.
- check.py warns on a name with an unlisted verb, no object, or more than four words.
- Every current skill conforms and check.py reports no naming warning.
- Every reference to a renamed skill outside history is updated, including .claude/skills links.

## Plan
1. Rule and verb list in .agents/skills/AGENTS.md. 2. check.py warning and tests. 3. Rename three skills and update references and symlinks. 4. Overlap review already checks names (APP-0002).

## Dependencies
- APP-0002

## Resolution
Implemented in `.agents/skills/AGENTS.md`, `scripts/check.py`, `scripts/tests/test_check.py`, `scripts/README.md`, the three renamed skill folders, and every reference outside history. Backlog rows keep the old names as history. Review fixed tmp output file names in the renamed skills.

# APP-0005
## Title
Management processes: target scope and default cadence on every process, and a due-or-completed management checklist

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Add a system-wide set of recurring management reviews that check the application as a whole is working and force exceptions to resolution. Every process names its target scope and default cadence, management processes live in their own lifecycle file with an owner, a cadence, and a reporting path, and a checklist shows which are due or completed. Source: the maintenance application's APP-0090, with its Global Delivery Review (APP-0087) as an example.

### Problem and Trigger
Processes carry only a free-text cadence, so no schedule of what is due can be built, and nothing checks on a set rhythm that the system as a whole conforms to its approach and that exceptions are being resolved. It affects the managers who own those reviews and the people who report to them.

### Desired Outcome
`formats/system/process.md` gains required `## Target Scope` (such as Client, Prospect, Management, or Application) and `## Default Cadence` (On Demand, Daily, Weekly, Monthly, Quarterly, or Annually) on every process. A lifecycle file `process/management.md` holds management processes with an owning role, a cadence, a `## Reporting` field, and one skill that completes each. A management checklist, a governed system record with its own format, shows each as due or completed for the current period, computed by a script. The template ships the mechanism and one example review; an organization defines the rest through `setup-application` or `improve-process`.

### In Scope
- The two new process fields and their checks.
- `process/management.md` and its inventory row.
- The management checklist format, record, and script.
- One example management review and its skill.

### Out of Scope
- The specific reviews an organization needs.
- Client health scoring.

### Mechanisms and Records Affected
`formats/system/process.md` (version bump), `process/README.md` and `process/AGENTS.md`, a new `process/management.md`, a new `formats/system/management-checklist.md` and `system/management-checklist.md`, a new script, `scripts/check.py`, and `setup-application`.

### Constraints
A management process has no client facts. Existing processes keep their names and stages.

### Why Held
It becomes urgent when the operator runs more than a handful of recurring reviews by memory.

### Open Points
None

## Refined Requirement
Every process names a required Target Scope (Client, Prospect, Management, or Application) and Default Cadence (On Demand, Daily, Weekly, Monthly, Quarterly, or Annually). Management processes live only in process/management.md, name a Reporting recipient role and record, and are completed by one skill. A governed system record, system/management-checklist.md, logs each completion and scripts/management-checklist.py computes which reviews are due or completed for the current period. The template ships the mechanism and one example, the monthly Application Health Review with its review-application-health skill.

## Acceptance Criteria
- check.py requires Target Scope and Default Cadence on every process and rejects values outside their vocabularies.
- A Management process outside process/management.md, without Reporting, or with more than one completing skill fails.
- A checklist row for an unknown process or a period not matching its cadence fails.
- scripts/management-checklist.py shows the example review as Due, then Completed once a row is logged.
- check.py and the tests pass.

## Plan
1. Process format version 5 and the management-checklist format. 2. process/management.md, the checklist record, and the review-application-health skill. 3. check.py checks and scripts/management-checklist.py. 4. Inventories, docs, and tests.

## Dependencies
None

## Resolution
Implemented in `formats/system/process.md`, `formats/system/management-checklist.md`, `process/management.md`, `system/management-checklist.md`, `scripts/check.py`, `scripts/management-checklist.py`, `scripts/tests/test_check.py`, `.agents/skills/review-application-health/SKILL.md`, and the READMEs and docs that inventory them. Review fixed stale docs. Reporting is modeled as a recipient role and a record path.

# APP-0006
## Title
Fast standard check and test runs: framework-and-changed-clients scope and a parallel test runner

## Kind
Chore

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Keep `scripts/check.py` and the test suite fast as clients accumulate. The standard `check.py` run lints the framework and only the client folders changed since the remote main branch, `--all` and the full test suite are a rare, exceptional case run at merge, and a parallel runner splits the suite. Source: the maintenance application's APP-0091.

### Problem and Trigger
`check.py` lints the whole repository on every run and the tests copy the live repository, so the standard run slows with every client added. In the maintenance application a full test run reached over an hour. It affects every operator and every backlog build.

### Desired Outcome
The standard `check.py` run checks the framework plus the clients changed since the remote main branch, widening itself with a reason line when an input every client lints against changed. `--all`, `--framework`, and named slugs are supported. Hot paths are cached. `scripts/run-tests.py` splits the suite across workers, tests copy only what they need, and a live-tree test runs only with `--full`. Neither run fails a test that passes today, and `--all` prints what the old no-argument run printed.

### In Scope
- The standard scope, `--all`, `--framework`, and named slugs.
- Caching of the hot paths.
- A parallel test runner and trimmed fixtures.
- Updating the skills and processes that run `check.py` so the rare full run happens at merge.

### Out of Scope
- Any new lint rule.

### Mechanisms and Records Affected
`scripts/check.py`, a new `scripts/run-tests.py`, `scripts/tests/`, `scripts/README.md`, `AGENTS.md` (the check instruction), and `process-backlog` and `improve-process`, which run the full check at merge.

### Constraints
`check.py` stays read-only on governed documents and uses only the standard library.

### Why Held
The template has few clients, so it is fast now. It becomes urgent as clients accumulate.

### Open Points
None

## Refined Requirement
The standard check.py run checks the framework and only the client folders changed since the remote main branch, widening to every client with a reason line when an input every client lints against changed or git cannot say. --all, --framework, and named slugs are supported, hot paths are cached, and scripts/run-tests.py splits the suite across workers with a live-tree test only under --full. improve-process and process-backlog run the full check at merge.

## Acceptance Criteria
- Standard run prints a scope line and skips unchanged clients.
- A shared-input change widens to every client with a reason.
- --all prints what the old run printed; --framework and named slugs work.
- run-tests.py runs the suite in parallel and --full adds the live-tree test.
- check.py and the tests pass.
- Root AGENTS.md is deliberately unchanged: its check instruction stays correct and editing it would force a global-context version bump.

## Plan
1. Scope selection, flags and caching in scripts/check.py. 2. scripts/run-tests.py and trimmed fixtures. 3. Tests. 4. scripts/README.md. 5. improve-process and process-backlog run check.py --all.

## Dependencies
None

## Resolution
Implemented in `scripts/check.py`, `scripts/run-tests.py`, `scripts/tests/test_check.py`, `scripts/README.md`, `.agents/skills/improve-process/SKILL.md`, and `.agents/skills/process-backlog/SKILL.md`. Root `AGENTS.md` was deliberately left unchanged. Review added `clients/README.md` to the widening inputs.

# APP-0007
## Title
Date-proof checks and tests: one simulated today

## Kind
Chore

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Make `scripts/check.py`, every other script that reads the date, and the test suite take today's date from one source so tests stay green on any day. Source: the maintenance application's APP-0092.

### Problem and Trigger
Date-dependent tests that use fixed dates start failing once those dates pass, and nothing can run the scripts as of another date, so no one can show that a test survives the calendar. It affects every operator and every backlog build.

### Desired Outcome
A test-only environment variable overrides today, with an empty value counting as unset and a malformed value exiting with a one-line error. `scripts/run-tests.py --today YYYY-MM-DD` sets it for every worker and an explicit `--today` option on a script still wins. One test helper is the tests' single clock, and no date-dependent test uses a literal date. The full run reports zero failures on the real date and when simulated on the 1st, 15th, and last day of every month across two years.

### In Scope
- The override variable and `--today`.
- A single test clock.
- Converting every date-dependent test and script read.

### Out of Scope
- Changing what any check decides.

### Mechanisms and Records Affected
`scripts/check.py`, any other script that reads the date, `scripts/run-tests.py`, `scripts/tests/`, and `scripts/README.md`.

### Constraints
With the variable unset, every script uses the real date.

### Why Held
It depends on the fast check and test runs item, which introduces the runner. It becomes urgent when a test fails only because a date passed.

### Open Points
None

## Refined Requirement
A test-only AINATIVE_TODAY variable (empty counts as unset, malformed exits with a one-line error) and a --today option on check.py and run-tests.py supply today's date from one source; the option wins. The tests have one clock helper. No script or test reads the real date for a decision today, so the mechanism is ready for the first consumer and no check decision changes.

## Acceptance Criteria
- check.py and run-tests.py accept --today and the variable with the stated precedence and errors.
- Tests read the date only through one clock helper.
- The suite passes on the real date and on simulated dates including a leap day and year boundaries (five sampled dates run, not the full two-year grid).

## Plan
1. today() and --today in scripts/check.py. 2. --today in scripts/run-tests.py. 3. One test clock and tests. 4. scripts/README.md.

## Dependencies
- APP-0006

## Resolution
Implemented in `scripts/check.py`, `scripts/run-tests.py`, `scripts/tests/test_check.py`, and `scripts/README.md`. Review fixed the handling of a bare or impossible --today. The full 72-date simulation grid was not run; five sampled dates passed.

# APP-0008
## Title
GitHub as the work layer: one definition of what lives where, issue-based work tracking, and automated sync

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Define GitHub as a system-native work layer, if the operator wants it built into the template. One governed record defines what lives in repository files and what lives in issues, sub-issues, projects, fields, and milestones. Open items, requests, and process runs are tracked as issues, with a run's progress in an issue's Status Notes. A script keeps GitHub equal to the repository, and a workflow does it automatically after each push to the main branch. Source: the maintenance application's APP-0077, APP-0080, and APP-0078.

### Problem and Trigger
Open items, requests, and process runs live in each client's `open-items.md`, where no one can assign, date, or count the work, and any GitHub copy drifts behind the repository whenever no one runs a sync. It affects every person tracking work.

### Desired Outcome
One format and one system record define what lives where, the issue types, what an issue may and may not hold (never credentials or personal contact details), and how work is assigned. A script run with each person's own `gh` login keeps GitHub equal to the repository, and a workflow keeps it equal within an hour of a push to the main branch with no one running a command. Someone checks it by changing a record in a commit to the main branch and seeing its issue update within the hour.

### In Scope
- The governing format and record.
- Issue types, fields, and the issue-content rule.
- The sync script and workflow.
- Moving `open-items.md` work to issues.

### Out of Scope
- Hosting, billing, or organization administration of GitHub.

### Mechanisms and Records Affected
A new `formats/system/` format and `system/` record, `system/external-systems.md`, `formats/clients/open-items.md`, `whats-next`, `client-status`, `review-open-issues`, `AGENTS.md`, a new script and workflow, and every skill that opens, reads, or closes an open item.

### Constraints
Never write a credential, contact detail, or personal data into an issue. The repository stays the source of truth for whatever the model keeps in files.

### Why Held
It is the largest and most opinionated item, and it waits until the operator decides GitHub belongs in the template.

### Open Points
None

## Refined Requirement
GitHub is an optional template module as the work layer. One governed record, system/work-layer.md (format system/work-layer), defines what lives in repository files and what lives in issues, the three issue types (Open Issue, In Flight Run, Backlog Item), what an issue may and may not hold (never a credential or personal contact detail), and routing by role label. scripts/sync-github.py keeps GitHub issues equal to the repository one way, from files to issues, and a workflow runs it after each push to main and hourly. The record ships Disabled. open-items.md and the other files stay the source of truth; moving their content into issues was deliberately not done.

## Acceptance Criteria
- system/work-layer.md validates against its format and ships Disabled, in which case the sync does nothing.
- When Enabled, the sync creates, edits, closes, and reopens issues to match the repository, never deletes an issue, and never writes a repository file.
- An item whose text holds a credential or contact detail is skipped and reported.
- The workflow runs the script on push to main and hourly.
- check.py and the tests pass (sync tested with a fake gh; never run against real GitHub).

## Plan
1. Work-layer format and record. 2. check.py lint_work_layer. 3. scripts/sync-github.py. 4. .github/workflows/sync-github.yml. 5. Inventories, docs, and tests.

## Dependencies
None

## Resolution
Implemented in `formats/system/work-layer.md`, `system/work-layer.md`, `scripts/check.py`, `scripts/sync-github.py`, `.github/workflows/sync-github.yml`, `scripts/tests/test_check.py`, and the READMEs and docs that inventory them. Review fixed date-as-phone and --repo bypass bugs. Not enabled and not run against real GitHub: the operator must set Status to Enabled and name the repository.

# APP-0009
## Title
Proactive runs: skills that run on a schedule or a trigger

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Let named skills run without a person typing them, so the system hands people finished pieces to review. A skill can be bound to a schedule or a trigger, and its result lands in the repository as a proposed change for a person to review. Source: the maintenance application's APP-0013, and its cancelled APP-0010 (unattended runs).

### Problem and Trigger
Every skill runs only when a person opens Claude Code and types it, so the system waits for people instead of handing them the next piece. The earlier unattended-runs request was cancelled as premature because no stage had yet run clean without correction.

### Desired Outcome
Named skills run on a schedule (a date or cadence) or a trigger (a new transcript, a new file in a client folder, a date in a plan) with nobody typing them. The result lands as a proposed change for a person to review and never as an unreviewed edit to a governed record. Each run records what ran, when, and on what trigger, and fails loudly when it lacks access to a system it needs. A stage becomes eligible once it has run clean, passing verification and human review without correction, for a stated period. Someone checks it by watching a client folder gain a proposed update after a trigger with nobody having run a skill.

### In Scope
- A way to bind a skill to a schedule or trigger.
- The proposed-change landing place and its review.
- A run record.
- The readiness condition.

### Out of Scope
- Autonomous edits to governed records.

### Mechanisms and Records Affected
`AGENTS.md` (Native Capabilities), the process format's Automation owners, `system/external-systems.md`, `scripts/`, and the skills that become eligible.

### Constraints
Never write a credential into a schedule or trigger definition. A governed record changes only through a person's review.

### Why Held
It waits until a stage has a track record of passing verification and review without correction.

### Open Points
None

## Refined Requirement
Skills can run on a schedule or a trigger with nobody typing them. A schedule or trigger is defined on an Automation stage in process/ (Automation: Recurring (<schedule>) or Automation: On Trigger (<trigger>)) and run by the agent environment, which the repository records but does not install. A run's result lands as a proposed change (a branch or pull request) for a person to review and never as an unreviewed edit to a governed record. Each run is logged in system/proactive-runs.md with its date, stage, skill, trigger, outcome, and proposal, and a run that lacks access fails loudly with a non-zero exit. A stage becomes eligible once it has at least 3 Accepted runs in the last 30 days and none Corrected, Rejected, or Failed, reported by scripts/proactive-runs.py.

## Acceptance Criteria
- An Automation stage can be owned by On Trigger and is accepted by check.py.
- A run row for a stage that is not a Recurring or On Trigger Automation stage, or with a bad outcome, missing proposal, or an email or credential in a cell, fails check.py.
- proactive-runs.py reports a stage eligible after 3 accepted runs in 30 days, and not eligible after a corrected, rejected, or failed run or when runs age out.
- check.py and the tests pass.
- Not delivered: no scheduler or trigger is installed, so the row's end-to-end check (a client folder gaining a proposed update after a trigger) needs the operator to wire one in their agent environment.

## Plan
1. Process format version 6 with the On Trigger owner form. 2. Proactive-runs format and record. 3. check.py lint_proactive_runs and eligibility. 4. scripts/proactive-runs.py. 5. Docs and tests.

## Dependencies
None

## Resolution
Implemented in `formats/system/process.md`, `formats/system/proactive-runs.md`, `system/proactive-runs.md`, `scripts/check.py`, `scripts/proactive-runs.py`, `scripts/tests/test_check.py`, `process/AGENTS.md`, `process/README.md`, and the READMEs and docs that inventory them. No scheduler is installed: the repository records schedules and triggers and the agent environment runs them. Root AGENTS.md and system/external-systems.md were not changed.

# APP-0010
## Title
Catalog maintenance skill: update-product discovery and, optionally, one file per product

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Add a skill that adds, edits, or retires an item in the organization's catalog of products and services and enforces discovery of every question the catalog needs answered. Source: the maintenance application's APP-0059, generalized.

### Problem and Trigger
The catalog is one library file, `system/products-and-services.md`, with no skill to maintain it, so entries are edited by hand and may omit questions the order form and sales need answered, such as service limits and exclusions.

### Desired Outcome
A skill interviews the operator for each field the format requires (description, standard price, deliverables, client responsibilities, service limits, exclusions) and writes the record. The description is client-facing and can be placed verbatim in an order form. A retired product is archived, not deleted, and `scripts/check.py` verifies that every reference to a product resolves. The catalog names no client and holds no price negotiated for one client.

### In Scope
- The `update-product` skill.
- Any format change the interview needs.
- Reference checks in `check.py`.

### Out of Scope
- Client-specific pricing.

### Mechanisms and Records Affected
A new `.agents/skills/update-product/SKILL.md`, `formats/system/products-and-services.md`, `system/products-and-services.md`, `formats/clients/order-form.md`, `.agents/skills/README.md`, and `scripts/check.py`.

### Constraints
The catalog is optional. `system/` holds no client fact, and an entry is never deleted.

### Why Held
The catalog is optional and small until the operator sells more than a few products.

### Open Points
None

## Refined Requirement
The catalog stays one file. The product format moves to version 2 with required `Deliverables`, `Client Responsibilities`, `Service Limits`, and `Exclusions` sections, and an `update-product` skill adds, edits, or retires an item by interview. A `Retired` item cannot appear in a `Draft` order form. References already resolve in `check.py`.

## Acceptance Criteria
- `update-product` interviews for every required field and writes the record.
- A product missing `Deliverables` fails `check.py`.
- A retired item on a draft order form fails; on a sent or signed order it passes.
- `check.py` and the tests pass.

## Plan
1. Format version 2. 2. `check.py` fields and retired-item check. 3. Tests. 4. `update-product` skill, skills README row, `setup-application` hand-off.

## Dependencies
None

## Resolution
Implemented in `formats/system/products-and-services.md`, `scripts/check.py`, `scripts/tests/test_check.py`, `.agents/skills/update-product/SKILL.md`, `.agents/skills/README.md`, and `.agents/skills/setup-application/SKILL.md`. Independent review added the retired-item check.

# APP-0011
## Title
Stable cross-references: formats, skills, and prose must not carry stale version or stage-number citations

## Kind
Chore

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Stop formats, skills, and prose from citing another document's version or a process's stage number in a way that goes stale. `scripts/check.py` flags a version citation that disagrees with the format's real version, and a rule says to cite stages by name, not number. Source: the maintenance application's APP-0004, APP-0008, APP-0021, APP-0025, and APP-0026.

### Problem and Trigger
The same bug recurred five times in the maintenance application: a skill named a format version the format had since left, a format's prose said one version while its title said another, a field-count sentence disagreed with its list, and a format cited "Stage 6" after the process was renumbered. Each cost a review finding. It affects every author and reviewer.

### Desired Outcome
`scripts/check.py` warns when a skill, format, or process cites a format version, written as a version number next to a format name, that differs from that format's own `format_version`, and when a format cites a process stage by number instead of by name. A short rule in `formats/README.md` and `.agents/skills/AGENTS.md` says to cite stages by name and versions only where required. Someone checks it by changing a format's version and seeing `check.py` flag each stale citation.

### In Scope
- The two checks and their tests.
- The rule text.
- Fixing the citations the checks find in the current files.

### Out of Scope
- Rewording history rows.

### Mechanisms and Records Affected
`scripts/check.py` and its tests, `formats/README.md`, `.agents/skills/AGENTS.md`, `process/AGENTS.md`, and any file the new checks flag.

### Constraints
History tables are not edited. A format's own version line stays authoritative.

### Why Held
It becomes urgent as processes are renumbered and formats bump versions.

### Open Points
None

## Refined Requirement
`scripts/check.py` warns when a skill, format, process, or `AGENTS.md` file cites another format's version and the number differs from that format's `format_version`, and when a stage is cited by number from `Stage 2` upward outside a `### Stage N:` heading. `Stage 1` and `Stage N` placeholders are structural and allowed. Sampling the current files found no stale citation. `system/`, `clients/`, `docs/` and `archive/` are not scanned.

## Acceptance Criteria
- Changing a format's version makes `check.py` warn on each stale citation of it.
- `Stage 3` cited in a format, skill, or process file warns; `Stage 1` and heading syntax do not.
- The two rules are stated in `formats/README.md`, `.agents/skills/AGENTS.md`, and `process/AGENTS.md`.
- The repository reports 0 errors and 0 warnings, and the tests pass.

## Plan
1. Rules in `formats/README.md`, `process/AGENTS.md`, `.agents/skills/AGENTS.md`.
2. Two regexes and a scan in `scripts/check.py`, warnings only.
3. Tests in `scripts/tests/test_check.py`.
4. `scripts/README.md` mention.

## Dependencies
None

## Resolution
Implemented in `scripts/check.py`, `scripts/tests/test_check.py`, `scripts/README.md`, `formats/README.md`, `.agents/skills/AGENTS.md`, and `process/AGENTS.md`. Independent review tightened the stage-heading exemption.

# APP-0012
## Title
Decision-log integrity checks: continuous numbering, one log, and no downgrade of a log defect

## Kind
Bug

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Tighten the decision-log checks so a malformed log cannot pass. A log is numbered with no gaps, appears once, and a defect in it is never demoted to a warning. Source: the maintenance application's APP-0028.

### Problem and Trigger
The template's `validate_decision_log` rejects duplicate and non-positive numbers, but a log numbered 1, 2, 99 passes and a repeated log section is not flagged. The maintenance application found the same gaps in its fresh-context review of its decision-log split.

### Desired Outcome
`formats/clients/decision-log.md` states the numbering rule (rows numbered exactly 1 through the row count, since a row is never removed or renumbered) and that the log is the one place decisions live. `scripts/check.py` errors on a numbering gap and on a repeated `# Decisions` section, and never demotes a decision-log finding to a warning. Someone checks it with a log numbered 1, 2, 99 and seeing an error.

### In Scope
- The numbering rule in the format.
- The two checks and their tests.
- Checking the existing logs still pass.

### Out of Scope
- Which decisions are recorded (see the decision-log detail item).

### Mechanisms and Records Affected
`formats/clients/decision-log.md` (version bump), `scripts/check.py` and its tests, and every client's `decision-log.md` header if the version changes.

### Constraints
A decision row is never removed or reworded and its number is never reused.

### Why Held
The gap is small and no client log has failed on it yet.

### Open Points
None

## Refined Requirement
A decision log is numbered exactly 1 through its row count in file order, `# Decisions` appears exactly once, and a decision-log defect is always an error and never a warning. The format moves to version 3. No client folders exist, so no existing log needs migration.

## Acceptance Criteria
- `formats/clients/decision-log.md` states the numbering rule and the one-log rule at version 3.
- A log numbered 1, 2, 99 makes `check.py` report an error.
- A log with a repeated `# Decisions` section fails.
- A valid log numbered 1 to N passes.
- `python3 scripts/check.py` and the test suite pass.
- Out of scope: which decisions are recorded, and editing existing rows.

## Plan
1. `formats/clients/decision-log.md` to version 3 with the numbering and single-log rules and checks.
2. `scripts/check.py` `validate_decision_log`: error on a numbering gap, and confirm no decision-log finding is demoted to a warning.
3. `scripts/tests/test_check.py`: version 3 fixtures and tests for a gap, a log starting at 2, a repeated section, and no demotion.
4. Verify `.agents/skills/setup-client/SKILL.md` needs no change.

## Dependencies
None

## Resolution
Implemented in `formats/clients/decision-log.md` (version 3, numbering and one-log rules), `scripts/check.py` (error on a numbering gap), and `scripts/tests/test_check.py` (version 3 fixtures and five new tests). Independent review found no misses.

# APP-0013
## Title
Tune decision-log detail so it records only substantive decisions that inform future decisions

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-02

## Request
### Statement
Decision logs risk capturing items that are too small, atomic, or tiny. Tune the level of detail captured so the log focuses on substantive decisions that impact and inform future decisions, not every decision.

### Problem and Trigger
The template's `formats/clients/decision-log.md` says closing an issue in `open-items.md` appends exactly one decision row, so every closed issue becomes a decision regardless of size. An agent reads the log before asking the operator a question, and trivial rows crowd out the ones that settle later questions. The meta application's APP-0027, which would add one row per independent-review finding, prompted the concern. It affects every operator and agent that reads a client's log.

### Desired Outcome
The format defines a significance test for a decision row and says what is not recorded. A closed issue that settles nothing future work needs closes without a row. Someone checks it by closing one trivial and one substantive issue and finding a row only for the substantive one.

### In Scope
- The significance test and examples in the decision-log format.
- Changing the "exactly one row per closed issue" rule.
- `review-open-issues`, which writes decision rows.
- A `check.py` change if the rule loosens.
- A guide for reviewers: record the substantive decisions from a review, not every finding.

### Out of Scope
- Deleting or rewording existing rows, since history is never edited.
- The decision-log integrity checks (`APP-0012`).
- Decision rows in the application's own backlog.

### Mechanisms and Records Affected
`formats/clients/decision-log.md` and `formats/clients/open-items.md` (the close rule), `.agents/skills/review-open-issues`, `.agents/skills/improve-process` (the review closure), `scripts/check.py` and its tests, and `AGENTS.md`.

### Constraints
History rows are never removed or reworded, the log stays per client, and no client fact enters `system/`.

### Why Held
It becomes urgent when a client's log is long enough that an agent stops finding the decisions that matter.

### Open Points
None

## Refined Requirement
A decision row is recorded only if it changes a document's structure or a rule, or would plausibly change how a future question is answered. Typo and wording fixes, values that merely confirm a source, and one row per review finding are not recorded. An issue closed without a row has a `Resolution` starting `No decision recorded:` plus a short reason. This replaces the "exactly one row per closed issue" rule. `open-items` moves to version 5 and `decision-log` to version 4.

## Acceptance Criteria
- The decision-log format defines the significance test and the not-recorded list.
- A trivial issue closed with the `No decision recorded:` marker and no row passes `check.py`.
- A substantive issue closed with a row passes.
- A closed issue with neither a row nor the marker fails.
- A closed issue cited by two decisions fails.
- `check.py` and the tests pass.
- Out of scope: editing existing rows, the integrity checks, and decision rows in the application backlog.

## Plan
1. `formats/clients/open-items.md` to version 5 with the new close rule and check.
2. `formats/clients/decision-log.md` to version 4 with the significance test, examples, at-most-one rule, check and reviewer guide.
3. `scripts/check.py` `cross_check_decisions` takes closed issues' resolutions and enforces the new rule.
4. `scripts/tests/test_check.py` fixtures and tests.
5. `.agents/skills/review-open-issues/SKILL.md` decision step.
6. `.agents/skills/improve-process/SKILL.md` review-finding note.
7. Check `AGENTS.md`; expect no change.

## Dependencies
None

## Resolution
Implemented in `formats/clients/decision-log.md` (version 4, significance test), `formats/clients/open-items.md` (version 5, `No decision recorded:` closure), `scripts/check.py` and `scripts/tests/test_check.py` (at-most-one citation and marker check, three new tests), `.agents/skills/review-open-issues/SKILL.md` and `.agents/skills/improve-process/SKILL.md`. Independent review found one missed Purpose sentence, which it fixed.

# APP-0014
## Title
Default external-system stack: Google Workspace Business Standard, Slack Pro, and GitHub Team as the normalized baseline

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-07

## Request
### Statement
Normalize this system to use a few external apps as defaults in external-systems.md. These apps will be the minimum stack available: Google Apps Business Standard, Slack Pro, and GitHub (GitHub Issues, GitHub Projects). Instruct the app to default to, for example, sending email via Gmail, scheduling appointments via Calendar, setting up appointment request links via Calendar, getting signatures via the signature tool, and notetaking through Google Meet. GitHub Team is the license agreement, and GitHub licenses are guaranteed to be active.

### Problem and Trigger
`system/external-systems.md` is `None`, so each deployment chooses its own tools, and agents improvise how to send email, book meetings, get signatures, take notes, and track work. The template has no standard baseline. The GitHub work layer (`system/work-layer.md`) exists but ships `Disabled`, and nothing requires turning it on, even though GitHub licenses are guaranteed. This affects every operator and every agent that takes an external action.

### Desired Outcome
The template ships `system/external-systems.md` with seven `Planned` records: `gmail`, `google-calendar`, `google-meet`, `google-drive`, `google-docs-esignature`, `slack`, and `github`. Each record's `## Purpose` and `## Coordination Guidance` name the default tool for each action. Someone checks this by asking how the application does an action (for example "how does it request a signature?") and finding exactly one answer in that file. `setup-application` starts from these records and has the operator confirm, activate, or retire each one. `setup-application` cannot graduate until `system/work-layer.md` is `Enabled` and names the repository as `owner/name`.

### In Scope
Defaults recorded in Coordination Guidance:
- Gmail: send, reply to, and forward client and internal email. Draft first and send only once a person approves. File threads under client labels.
- Google Calendar: create events with a Meet link, check free/busy, send invites from Calendar, and use appointment booking pages for appointment request links.
- Google Docs eSignature: request and track signatures on Docs and PDFs.
- Google Meet: record meetings, keep transcripts, and use "Take notes for me" for notes. Summaries and action items from the notes go back into the repository record.
- Google Drive: one shared drive or folder per client. Repository records link to Drive files and never copy them. Docs, Sheets, and Slides hold the client-facing documents that `formats/external/` contracts describe. Forms handle intake, and Groups provide role-based mailing lists.
- Slack: channels and threads for internal coordination with one internal channel per client, Slack Connect for shared client channels, and application notifications posted to the owning role's channel or user group. Also huddles, canvases, and lists (as copies, never the source of truth), Workflow Builder, scheduled messages and reminders, and the GitHub and Google apps.
- GitHub: the repository as the system of record for governed documents, with PR review under branch protection and CODEOWNERS. Issues (issue types, sub-issues, labels, assignees, milestones) as defined in `system/work-layer.md`, which the `github` record points to rather than repeats. Projects with custom fields, iterations, and automations. Actions for scheduled and on-push automation.
- Category vocabulary gains Messaging, Meetings, and Signatures.
- `setup-application` gets a required step that sets `system/work-layer.md` to `Enabled` with the repository as `owner/name`.
- Changes to the existing `scripts/sync-github.py` and `sync-github` workflow, only if the required step needs them.

### Out of Scope
- New integrations or scripts that call these APIs.
- Google Chat and Google Sites.
- A CRM.
- Billing and administration of the tools.
- Paid add-ons and higher tiers, including Slack AI, GitHub plans above Team, and Workspace tiers above Business Standard.
- Shipping the template's own work layer `Enabled`. It ships `Disabled` and is turned on during `setup-application`.

### Mechanisms and Records Affected
- `formats/system/external-systems.md`: version 3, adding the Messaging, Meetings, and Signatures categories.
- `system/external-systems.md`: seven `Planned` records on format version 3. Purpose and Coordination Guidance are filled. Data Mapping, System Administration, and User Connection are `None`.
- `scripts/check.py`: the hardcoded category list.
- `scripts/tests/test_check.py`: the version 2 test files.
- `setup-application`: step 5 starts from the shipped records, and its graduation requires the work layer to be `Enabled`.
- `setup-user`, `remove-user`, and `setup-my-integrations`: to be checked, with no logic change expected.
- `docs/build-any-ai-application.md` and `system/README.md`: a sentence naming the default stack.
- Root `AGENTS.md` and the work-layer format stay unchanged.
- No active documents need migrating.

### Constraints
- The repository stays the source of truth. A decision that exists only in Slack, email, or a Meet transcript is recorded back in the repository.
- `setup-client` still never searches Slack, email, or Drive to fill a gap.
- No credential, setup URL, or client fact goes into `system/`. No setup step is invented.
- An agent never sends email or a signature request without a person's approval.
- Client isolation carries into Slack and Drive: no cross-client channels or folders.
- Every listed default must be included in Workspace Business Standard, Slack Pro, or GitHub Team. During `process-backlog`, each is checked against current vendor documentation, and any default not included is dropped.

### Why Held
The template works without it. It becomes urgent when the first real deployment connects these tools.

### Open Points
None

## Refined Requirement
The template ships `system/external-systems.md` on format version 3 with seven `Planned` records for the minimum stack: `gmail`, `google-calendar`, `google-meet`, `google-drive`, and `google-docs-esignature` (Google Workspace Business Standard), `slack` (Slack Pro), and `github` (GitHub Team). Each record's Purpose and Coordination Guidance name exactly one default tool per action, and Data Mapping, System Administration, User Connection, and Owner are `None`. The category vocabulary gains Messaging, Meetings, and Signatures. A full no-request `setup-application` run starts from the shipped records and cannot graduate until `system/work-layer.md` is `Enabled` with the repository as `owner/name`. A narrow requested change is not blocked by that rule. The template's own work layer stays `Disabled`, and `check.py` does not enforce `Enabled`. The work-layer format moves to version 2 with wording only: it no longer calls GitHub optional. Root `AGENTS.md` is unchanged. Edition check (2026-12-07): every listed default is included in Business Standard, Slack Pro, or GitHub Team, and nothing was dropped.

## Acceptance Criteria
- `formats/system/external-systems.md` is version 3 with Messaging, Meetings, and Signatures. `check.py` accepts them and still rejects an unknown category.
- `system/external-systems.md` is format version 3 with the seven `Planned` records, each with Purpose and Coordination Guidance, and with Data Mapping, System Administration, User Connection, and Owner `None`.
- Each action in the Statement (send email, schedule, appointment request links, signatures, notetaking) has exactly one default named across the records.
- `setup-application` starts from the shipped records. A no-request run cannot graduate until the work layer is `Enabled` with `owner/name`, and a requested change is not blocked by it.
- `system/work-layer.md` stays `Disabled` on format version 2, the work-layer format no longer calls GitHub optional, and `check.py` passes.
- `setup-user`, `remove-user`, and `setup-my-integrations` need no change and cover the new records.
- `docs/build-any-ai-application.md` and `system/README.md` name the default stack.
- `scripts/setup-scripts.py`, `check.py --all`, and the test suite pass.

## Plan
1. External-systems format version 3 (categories, Purpose, shipped-defaults rule). 2. The seven records in `system/external-systems.md`. 3. Work-layer format version 2 (wording only) and the `system/work-layer.md` header. 4. `setup-application`: start from the shipped records, a required Enable the work layer step, and a graduation clause for no-request runs. 5. The `check.py` categories, test fixtures, and a new category test. 6. `system/README.md`, `docs/build-any-ai-application.md`, and the skills inventory if needed.

## Dependencies
None

## Resolution
Implemented in `formats/system/external-systems.md` (version 3: Messaging, Meetings, and Signatures categories, the default stack in Purpose, and a shipped-defaults rule), `system/external-systems.md` (seven `Planned` records), `formats/system/work-layer.md` (version 2, wording only) and the `system/work-layer.md` header, `.agents/skills/setup-application/SKILL.md` (starts from the shipped records, with a required Enable the work layer step and graduation clause for no-request runs), `scripts/check.py` (categories), `scripts/tests/test_check.py` (version 3 fixture and a category test), `.agents/skills/README.md`, `system/README.md`, and `docs/build-any-ai-application.md`. Edition check on 2026-12-07 dropped nothing. Independent review trimmed guidance the operator had not approved, limited the no-search rule to `setup-client`, and removed a clause that would have blocked a requested change.

# APP-0015
## Title
review-source-backlog skill: review another application's backlog and adopt useful items into this one

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Create a 'harvest-from-application-backlog' skill. What this skill does is look at the backlog of an application that is implemented using the generic AI native application framework and reviews each item to determine if any should be promoted to the generic application as a paradigm across all applications implemented on the framework. Skill is available only to system-administrator role. Prompt the user at the start of the skill for the location of the backlog file to read. The skill can ship with the app, as any application should be able to look at another application and pull in a feature from it that it thinks is useful; when run in the context of the template application it would then be available via the upgrade-app skill. Keep it as a distinct skill: it should call add-to-backlog to add in the items it finds, but its run mode and recording are different enough to have a different skill front end, and it keeps its own records of reviews of specific backlogs and dispositions of the features in those backlogs. (Name changed to `review-source-backlog` to meet the skill naming rule.)

### Problem and Trigger
Applications are now being built on the framework, and moving their backlog items into the template is done by hand: rows APP-0001 to APP-0013 each cite "Source: the maintenance application's APP-NNNN". There is no repeatable review, and nothing records which source items were already looked at and turned down, so each pass repeats that work. It affects System Administrators who maintain the template or any application that wants to adopt another application's work.

### Desired Outcome
A `review-source-backlog` skill, run in any application built on the framework, asks for the path of another application's backlog file. It proposes a short application name from that repository's root `AGENTS.md` or its folder name for the operator to confirm. It then gives every parseable source row one verdict: Adopt, Not Applicable, Already Covered (naming the row or mechanism that already covers it), or Defer. Each Adopt goes to `add-to-backlog` as a drafted request rewritten in this repository's terms. The operator confirms it through that skill's playback, and it becomes a new `Proposed` row whose Statement ends "Source: <application>'s APP-NNNN". Several source rows may merge into one row. The skill keeps its own governed record of each review of a source backlog and of each source row's verdict, the row's Status and a fingerprint of its text, and the adopted heading. A later run skips rows whose Status and fingerprint have not changed. `scripts/check.py` fails a record row with an unknown verdict, a missing source heading, or an Adopt that names a backlog heading that does not exist. Run in the template, an adopted item reaches applications through `upgrade-app` once implemented. Someone checks it by running the skill in the template on the maintenance application's backlog and seeing the record fill in and the adopted rows appear, then running it again and seeing only changed rows offered.

### In Scope
- The `review-source-backlog` skill, with `roles: system-administrator` only, shipped with every application.
- Prompting for the source backlog path and confirming the application name.
- Reading any source backlog format version that has `# APP-NNNN` headings, `## Title`, and `## Status`; unparseable rows are listed and skipped without stopping the run.
- Reviewing every source row whatever its status, showing that status.
- The four verdicts and the hand-off of each Adopt to `add-to-backlog`.
- The skill's own governed record of reviews and verdicts, with change detection by Status and fingerprint, and its `check.py` checks.

### Out of Scope
- Implementing adopted items, which is `process-backlog`.
- Writing anything in the source repository, including marking items there as adopted.
- Harvesting anything other than backlog items, such as skills or formats directly.
- Picking up template changes in an application, which is `upgrade-app`.
- A template-only marker: the skill ships with every application.

### Mechanisms and Records Affected
A new `.agents/skills/review-source-backlog/SKILL.md`, its row in `.agents/skills/README.md`, and a run of `scripts/setup-scripts.py`. `.agents/skills/add-to-backlog/SKILL.md`, to accept a request handed over from `review-source-backlog` with its Source line. A new format `formats/system/source-backlog-reviews.md` and record `system/source-backlog-reviews.md`, written only by this skill, and the `formats/README.md` and `system/README.md` inventories. `system/AGENTS.md` (what `system/` may store). `scripts/check.py`, its tests, and `scripts/README.md`. `docs/build-any-ai-application.md` (the shared-records list, the starting skills, and the layout). No existing record needs migrating.

### Constraints
The source repository is read-only. No client name, client fact, or client-specific term from a source row enters this repository. Nothing is invented: an adopted row states only what the source row and the operator's answers support. Existing backlog rows are never edited. The skill name follows the verb-object rule, and the fresh-context overlap review was run, with the operator confirming that no existing skill fits as a mode.

### Why Held
It waits until the next pass over the maintenance application's backlog, and becomes urgent when that pass starts or when a second application is running on the framework.

### Open Points
None

## Refined Requirement
A shipped review-source-backlog skill (roles: system-administrator) asks for another application's backlog path, confirms an application name, and runs scripts/source-backlog.py, which reads the source read-only and reports each row's heading, title, status, 12-hex SHA-256 fingerprint, and state (New, Changed, Unchanged, Deferred) against system/source-backlog-reviews.md, plus unparsed rows. Unchanged rows with a verdict other than Defer are skipped. The operator gives each offered row a verdict (Adopt, Not Applicable, Already Covered, Defer). Each Adopt is handed to add-to-backlog as a drafted request ending with a Source line, confirmed through its normal interview and playback; a Duplicate becomes Already Covered. The skill appends one Reviews row and one Dispositions row per verdict to the append-only record, which stores no source path, email, or credential. Root AGENTS.md and process/ are unchanged.

## Acceptance Criteria
- review-source-backlog exists with roles system-administrator, has a skills README row, and is linked under .claude/skills.
- source-backlog.py on a fixture reports each row's state and unparsed rows and leaves the source byte-identical.
- After dispositions are recorded, an unchanged source offers only Defer rows, and an edited row is offered as Changed.
- check.py fails an unknown verdict, an Adopt naming a missing backlog heading, Already Covered without a Reference, a dangling Review, a bad fingerprint, and an email in a cell, and passes a valid record.
- add-to-backlog documents the handed-over request and keeps its interview and playback.
- setup-scripts.py --check, check.py --all, and run-tests.py pass.
- Out of scope: running the skill against the maintenance application, a template-only marker, and writing to a source repository.

## Plan
1. New format formats/system/source-backlog-reviews.md and empty record system/source-backlog-reviews.md, with formats, system, and system AGENTS inventories. 2. New review-source-backlog skill, add-to-backlog handed-over request, skills README, setup-scripts.py. 3. scripts/source-backlog.py and check.py lint_source_backlog_reviews. 4. Tests and scripts/README.md. 5. Blueprint lists and layout.

## Dependencies
None

## Resolution
Implemented in `formats/system/source-backlog-reviews.md` (version 1), `system/source-backlog-reviews.md`, `.agents/skills/review-source-backlog/SKILL.md` and its `.claude/skills` link, `.agents/skills/add-to-backlog/SKILL.md` (handed-over request), `.agents/skills/README.md`, `scripts/source-backlog.py`, `scripts/check.py` (`lint_source_backlog_reviews`), `scripts/tests/test_check.py`, `scripts/README.md`, `formats/README.md`, `system/README.md`, `system/AGENTS.md`, and `docs/build-any-ai-application.md`. A helper script computes fingerprints and row states so change detection is deterministic. Independent review added help output to the script, the exact Source-line form, per-verdict Reference and header rules in the skill, a definition of the latest disposition, and two negative tests. Not yet run against a real source backlog.

# APP-0016
## Title
Account owner on every client, with Customer Success Manager as the default owning role

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Name one owner for every client account. Each client records the role that owns its account, and the owner is the one Active user assigned to the client who holds that role as their primary role, checked by `scripts/check.py`. In addition, the customer-success-manager role becomes the default in the system for owning an account and running all ongoing account management activities for that account. Source: the maintenance application's APP-0118, APP-0102.

### Problem and Trigger
A client can have several assigned users in `system/users.md`, but none is named as the account's owner, and nothing checks that an owner exists or is still Active. `formats/clients/client.md` (version 4) has no owner field and `## Assigned Clients` is routing metadata only. Clients do not know who their one contact is, and handovers have no anchor. It affects every operator who serves clients, and every client.

### Desired Outcome
`client.md` has a required `## Owner Role` under `# General Information`, holding one Active role slug from `system/user-roles.md`, with `customer-success-manager` as the format's default. The account owner is the one Active user whose `## Assigned Clients` names the client and whose Primary Role equals the Owner Role. `check.py` reports an error when two users qualify and a warning naming the client when none does. `setup-client` proposes `customer-success-manager` and accepts any other Active role; when that role is not Active it asks with no default. `report-client-status` shows the owner, and `sync-github.py` labels each client's Open Issue issues `role:<Owner Role>` so the work layer routes them to the account owner's role. The `customer-success-manager` role record says it owns each client account by default and runs all ongoing account management for it, and `setup-application` and `improve-process` propose it as stage owner and Supervisor Role for account-management work. Someone checks it by giving one client two qualifying users and seeing the error, then none and seeing the warning.

### In Scope
- The `## Owner Role` field, its default, and the client format version bump.
- The two `check.py` rules and their tests.
- `setup-client` proposing the default Owner Role.
- `report-client-status` showing the owner.
- The work layer labelling a client's Open Issue issues with its Owner Role.
- `remove-user` warning when the user it retires owns a client.
- The `customer-success-manager` role record's Purpose and Core Tasks.
- `setup-application` and `improve-process` proposing the role as owner and supervisor of account-management stages.
- Client-facing account-management skills keeping the role in their `roles`.

### Out of Scope
- An `account-owner` token for process stage owners.
- Naming the owner, or their email or phone, in client-facing output, and a phone field on users.
- The account handover itself (a separate item).
- Assigning users to clients, which stays with `setup-user`.
- Requiring the `customer-success-manager` role to exist: an application may rename or retire it.

### Mechanisms and Records Affected
`formats/clients/client.md` (version 4 to 5), `system/user-roles.md` (the `customer-success-manager` record), `scripts/check.py`, its tests, and `scripts/README.md`, `.agents/skills/setup-client/SKILL.md`, `report-client-status/SKILL.md`, `remove-user/SKILL.md`, `setup-application/SKILL.md`, and `improve-process/SKILL.md`, `clients/README.md` if it describes `client.md` fields, `system/work-layer.md` (and `formats/system/work-layer.md` if the rule lives there), `scripts/sync-github.py` and its tests, and `docs/build-any-ai-application.md` (the default role). No client folders exist, so no active document needs migrating.

### Constraints
The field holds a role slug, never a person's name or email, so no staff member is named in a client folder. Client isolation holds: the check reads only that client's slug in users' `## Assigned Clients`, which stays routing metadata. Changing the Owner Role after setup is an edit to `client.md` with a decision-log row.

### Why Held
No client folders exist yet. It becomes urgent when a second user starts serving clients.

### Open Points
None

## Refined Requirement
client.md (format clients/client, version 6 to 7) gains a required ## Owner Role, the last field of # General Information, holding one Active role slug; setup-client proposes customer-success-manager. The account owner is derived: the one Active user whose ## Assigned Clients names the client and whose Primary Role equals the Owner Role. check.py errors on an unknown or non-Active Owner Role and on two or more qualifying users, and warns naming the client when none qualifies, reading only that client's slug in users' Assigned Clients. client-issues.py open defaults --role to the client's Owner Role (an explicit Active role wins); this replaces the sync-github.py labelling, since client issues are native GitHub issues since APP-0018. report-client-status shows the Owner Role and the owner's email (tmp/ only); remove-user lists the clients the user owns and points to setup-user for a successor; changing the Owner Role is a client.md edit plus a decision-log row (Area Client, Source operator). The customer-success-manager role owns each client account by default and runs all ongoing account management; setup-application and improve-process propose it as stage owner and Supervisor Role for account-management work when it is Active. Decisions H1-H9 in the plan.

## Acceptance Criteria
- A test client with Owner Role customer-success-manager passes check.py with exactly one qualifying Active user, fails with two, and warns naming the client with none.
- An unknown or Retired Owner Role is an error.
- client-issues.py open without --role labels the issue role:<Owner Role>; an explicit --role wins.
- setup-client proposes customer-success-manager; report-client-status shows the owner; remove-user warns about the clients the user owns.
- The customer-success-manager role record says it owns client accounts by default.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0016.md

## Dependencies
None

## Resolution
client.md gains a required ## Owner Role (formats/clients/client.md version 6 to 7); the account owner is derived as the one Active user assigned to the client with that primary role, and check.py errors on an unknown or non-Active Owner Role or two owners and warns on none, reading only that client's slug. client-issues.py open defaults --role to the client's Owner Role. The customer-success-manager role owns each client account by default. Changed: formats/clients/client.md; system/user-roles.md; clients/AGENTS.md, clients/README.md; skills setup-client, report-client-status, remove-user, review-open-issues, setup-application, improve-process; scripts/check.py, scripts/client-issues.py, scripts/tests/test_check.py, scripts/README.md; docs/build-any-ai-application.md. The fresh-context review fixed seven gaps (format wording, a docs sentence, the scripts README row, the clients README line, a third no-owner reason, and two tests).

# APP-0017
## Title
update-client-owner: a forced end-to-end handover when a client's account owner changes

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Add a skill the incoming account owner runs to take over a client account end to end: confirm the new assignment, take over the outgoing owner's in-flight work, read the account, review every open issue, and draft a notice to the client introducing the new owner. The skill forces the whole handover rather than leaving it to memory. Source: the maintenance application's APP-0103.

### Problem and Trigger
When a client's owner changes, nothing makes the incoming owner take over in-flight work, read the account, review its open issues, or tell the client. `remove-user` hands work back only when a person is retired, not when an account moves between people who stay. Clients lose continuity and the new owner lacks context. It affects every client whose owner changes and the users on both sides.

### Desired Outcome
A new skill, `update-client-owner`, runs seven steps and does not report done until each has graduated:
1. Confirm the incoming owner is assigned through `setup-user`, and wait until they are.
2. Reassign the client's In Flight rows from the outgoing owner to the incoming one.
3. Write a handover brief to `tmp/`: the client status, the last 90 days of decision-log rows, the open issues, and the in-flight runs.
4. Walk the incoming owner through `review-open-issues`, so every Open issue has a Next Step naming who does what.
5. Draft a notice to the client introducing the new owner as a Gmail draft in the client's thread and label; a person approves and sends it.
6. List the client's Slack channel, Slack Connect channel, Drive folder, and Gmail label, and have the operator confirm the incoming owner has access to each and the outgoing owner's access is handled.
7. Optionally change the client's Owner Role, with a decision-log row.

A re-run checks each step's state and resumes. Someone checks it by handing a test client from one Customer Success Manager to another, then seeing the rows moved, the brief written, the notice drafted in Gmail, the access confirmed, and every Open issue with a Next Step.

### In Scope
- The `update-client-owner` skill, with `roles: customer-success-manager, system-administrator`, run by the incoming owner.
- The seven steps and their resume behaviour, including the Gmail draft notice and the external-access confirmation.
- Pointers from `setup-user`, when it changes a client's owner, and from `remove-user`, when the retired user owned a client, telling the operator to run it.

### Out of Scope
- Sending the client notice.
- Staffing decisions.
- Granting or removing access in external systems as an action of the skill; it only asks the operator to confirm.
- A handover process document or an In Flight row for the handover.
- An owner column on open issues.
- A decision-log row when the same role changes hands, which fails the log's significance test.

### Mechanisms and Records Affected
A new `.agents/skills/update-client-owner/SKILL.md`, its row in `.agents/skills/README.md`, and a run of `scripts/setup-scripts.py`. `.agents/skills/setup-user/SKILL.md` and `.agents/skills/remove-user/SKILL.md` gain the pointer. `docs/build-any-ai-application.md` (section 6.5 and the layout). No format or `check.py` change and no record to migrate.

### Constraints
No staff member's name is written into the client folder: the brief stays in `tmp/` and the notice is a Gmail draft, per `system/external-systems.md`. An In Flight `Responsible` follows its format: a user record's email or a role slug. Client isolation holds. The skill drafts and never sends. A role change with no change of person is only the Owner Role edit, with no handover. The fresh-context overlap review found no existing skill that fits as a mode, and the operator confirmed it.

### Why Held
It depends on the account owner item. It becomes urgent the first time a client's owner changes.

### Open Points
None

## Refined Requirement
A new skill update-client-owner (roles customer-success-manager and system-administrator), run by the incoming owner, forces a seven-step handover and reports done only when every step graduates: (1) wait until setup-user has assigned the incoming owner and the outgoing owner no longer qualifies, so exactly one account owner qualifies; (2) move process-runs.md In Flight rows whose Responsible is the outgoing owner's email to the incoming owner's email; (3) write a handover brief to tmp/update-client-owner-<slug>.md (status overview, 90 days of decisions, client issues, contracted products in force, in-flight runs); (4) run review-open-issues review mode so every open client issue has a Next Step; (5) draft a client notice as a Gmail draft in the client's thread and label, never sent; (6) have the operator confirm access for each per-client external space (Slack channel, Slack Connect, Drive folder, Gmail label); (7) optionally change the Owner Role with a decision-log row, relabelling open issues through a new client-issues.py update --role. A step ledger in the brief lets a re-run resume. setup-user and remove-user point to the skill. Decisions I1-I9 in the plan.

## Acceptance Criteria
- update-client-owner exists with the seven steps, the step ledger and resume, roles customer-success-manager and system-administrator, and an inventory row.
- Step 1 refuses to proceed while two owners or none qualify; In Flight rows move from the outgoing to the incoming owner's email.
- The brief is in tmp/, every open client issue gets a Next Step, the notice is a Gmail draft never sent, and access is confirmed per per-client external space.
- client-issues.py update --role relabels an issue, refuses a non-Active role and another client's issue.
- setup-user and remove-user point to the skill.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0017.md

## Dependencies
- APP-0016

## Resolution
New skill update-client-owner (roles customer-success-manager and system-administrator) forces a seven-step handover with a resumable step ledger in tmp/: one owner assigned, In Flight rows taken over, a handover brief, every open client issue given a Next Step, a Gmail client notice drafted and never sent, external access confirmed, and an optional Owner Role change with a decision row. client-issues.py gains update --role to relabel an issue's owning role. Changed: .agents/skills/update-client-owner/SKILL.md (new), .agents/skills/README.md, setup-user and remove-user (pointers), scripts/client-issues.py, scripts/tests/test_check.py, scripts/README.md, docs/build-any-ai-application.md. The fresh-context review fixed nine gaps in the skill text and the scripts README.

# APP-0018
## Title
Client issues and client asks tracked to an outcome: a Kind on every open item, a materiality rule, and asks with a due date, a default, and one reminder

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Track everything a client raises or owes us to an outcome. Every material issue a client raises, on any channel and to anyone, is logged and tracked unless the operator chooses not to log that one issue; a minor fix is simply done. Every ask of the client carries a due date, a stated default, and one reminder, and ends answered or with its default applied, with waiting on the client visible in the client's status. Source: the maintenance application's APP-0106, APP-0109.

### Problem and Trigger
A client's `open-items.md` `# Open` queue holds only missing or conflicting facts (`formats/clients/open-items.md` version 5). There is no place for an issue the client raises, or for something we need from the client with a due date, and no skill logs one. Material client issues raised on calls, in email, or to anyone go unrecorded, so the same matters are decided again and again. Work waiting on the client has no due date, reminder, or default, so it stalls with no rule for what happens next. It affects every client and every account owner.

### Desired Outcome
The `# Open` queue gains a `Kind` column (Gap, Client Issue, Client Ask) and `Due` and `Default` columns, required for a Client Ask and `—` otherwise; `# Closed` gains `Kind`. A materiality rule in the open-items format and `clients/AGENTS.md` says every material client issue is logged unless the operator declines that one issue, and minor fixes are just done. `review-open-issues` gains a `log` mode that proposes one Client Issue or Client Ask for the operator to confirm or decline. For a Client Ask it drafts a Gmail message under the client's label stating what is needed, why, the due date, and the default, and never sends it; the one reminder is a Gmail draft too. When the Google Meet notes of a client call surface a material issue or ask, the `log` mode records it with a link to the notes, never a copy. Client Issue and Client Ask rows sync to the work layer as Open Issue issues titled `[<slug> #<id>] <Kind>: <Area>`, and an ask's issue shows its Due and Default. `report-client-status` and `find-next-steps` flag an ask two business days before it is due for its one reminder. On the due date the ask closes through `review-open-issues`, answered or with a `Resolution` starting `Default applied:`. `report-client-status` lists open asks as Waiting on client. `check.py` fails a Client Ask without Due or Default, and a Gap or Client Issue with a Due. Someone checks it by logging a Client Issue and a Client Ask for a test client, declining to log a typo, and seeing the ask flagged before its due date and closed as default applied after it.

### In Scope
- The `Kind`, `Due`, and `Default` columns and the Kind vocabulary.
- The materiality rule.
- The `log` mode of `review-open-issues`, and closing an ask as answered or default applied.
- The reminder flag in `report-client-status` and `find-next-steps`, and Waiting on client in `report-client-status`.
- The `check.py` rules and their tests.
- `sync-github.py` reading the new columns, the Open Issue title format, and Due and Default on an ask's issue.
- Gmail drafts for an ask and its reminder, and logging from Google Meet notes.

### Out of Scope
- A Cause on every complaint and a weekly roll-up of repeats to the backlog.
- A dated notice on prolonged silence, which belongs with the pause and exit item.
- Sending anything automatically.
- Storing the text of a client's message.
- Issues of prospects.
- Content review windows.

### Mechanisms and Records Affected
`formats/clients/open-items.md` (version 5 to 6), `clients/AGENTS.md`, `scripts/check.py` and `scripts/sync-github.py` with their tests and `scripts/README.md`, `.agents/skills/review-open-issues/SKILL.md`, `setup-client/SKILL.md`, `report-client-status/SKILL.md`, `find-next-steps/SKILL.md`, `remove-user/SKILL.md`, and `.agents/skills/README.md`, `system/work-layer.md` (the Open Issue title format) and `formats/system/work-layer.md` if the mapping rule lives there, and `docs/build-any-ai-application.md`. No client folders exist, so no active document needs migrating.

### Constraints
A decision or ask that exists only in a Meet transcript, email, or Slack does not exist until it is logged here. An `Issue` or `Default` cell never holds a contact detail, a credential, or the text of a client's message, only a short statement. Client isolation holds. Rows are never deleted. Closing an item still follows the decision-log significance test.

### Why Held
No client folders exist yet. It becomes urgent when the first client is live and starts raising issues or owing inputs.

### Open Points
None

## Refined Requirement
At triage the operator changed the scope: "move the ownership of the issues queue into Github issues and remove the file system file for it. All client issues should be tracked in github and accessible from a "Client Issues" project the issues are added to." Client issues live only in GitHub Issues in the application's own repository; every one is added to a Client Issues GitHub Project; clients/<slug>/open-items.md and the clients/open-items format are retired. Process runs (In Flight, Completed) stay in the repository in clients/<slug>/process-runs.md, a new clients/process-runs format, and still sync as In Flight Run issues. The row's outcome carries into GitHub: Kind (Gap, Client Issue, Client Ask), the materiality rule, the log mode (including from Google Meet notes, linked never copied), an ask's Due, Default, and one reminder, closing answered or with "Default applied:", Waiting on client, and Gmail drafts never sent. Issues are titled [<slug>] <Kind>: <Area> - <summary>, labelled client:<slug>, kind:<kind>, area:<area>, and role:<slug>, carry the issue, next step, and for an ask Due and Default, and close with a Resolution comment; the project has Client, Kind, Area, Due, and Default fields and Status Open, Waiting on Client, or Closed. Issues may hold the issue, next step, and resolution text, never a contact detail, credential, payment number, or the text of a client's message. Skills touch client issues only through scripts/client-issues.py (list, open, update, close, remind) over gh, which enforces the Due and Default rules and adds each issue to the project. The decision-log Source is issue #<n>; the Areas vocabulary moves to the decision-log format. Client work requires the work layer Enabled, and client skills stop and point to setup-application when it is Disabled. The project is a cross-client view in GitHub only: a skill working one client filters by client:<slug> and never reads, cites, or copies another client's issues. check.py stays offline: it lints process-runs.md and the issue #<n> syntax and drops the open-items checks. The root AGENTS.md Never rule points to a client issue in GitHub, with global-context and AGENTS.md at version 3.

## Acceptance Criteria
- No open-items.md is required or written; clients/<slug>/process-runs.md holds the process runs and check.py lints it as it linted the run tables.
- client-issues.py open, against a fake gh, creates an issue titled and labelled as the refined requirement states and adds it to the Client Issues project; it refuses a Client Ask without Due or Default and a Due on a Gap or Client Issue.
- client-issues.py close posts the Resolution comment and closes the issue; remind lists open asks due within two business days.
- A decision-log Source of issue #<n> passes; open-items #<n> and an issue cited twice fail.
- review-open-issues has a log mode and works GitHub client issues; setup-client, report-client-status, find-next-steps, and remove-user name process-runs.md or client issues, and no skill names open-items.md.
- sync-github.py syncs In Flight Run issues from process-runs.md and no longer syncs Open Issues.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.
- Out of scope: a Cause on complaints and roll-ups, silence notices, sending anything, storing a client's message text, prospects' issues, and content review windows.

## Plan
1. AGENTS.md Never rule and formats/system/global-context.md (version 3). 2. process/README.md, process/AGENTS.md, formats/system/process.md. 3. New formats/clients/process-runs.md; formats/clients/open-items.md retired; formats/clients/decision-log.md, client.md, order-form.md, question-journal.md; formats/system/work-layer.md (version 3) with system/work-layer.md; formats/README.md and formats/AGENTS.md. 4. clients/AGENTS.md and clients/README.md. 5. review-open-issues, setup-client, report-client-status, find-next-steps, remove-user, improve-process, train-me, and the skills README. 6. New scripts/client-issues.py; sync-github.py; check.py with scripts/tests/test_check.py; scripts/README.md. 7. docs/build-any-ai-application.md. Full list: tmp/backlog-plan-APP-0018.md.

## Dependencies
None

## Resolution
Client issues now live only in GitHub Issues, added to a Client Issues project, and skills reach them only through the new scripts/client-issues.py (list, open, update, close, remind; tested against a fake gh). clients/<slug>/open-items.md and the clients/open-items format are retired; process runs moved to clients/<slug>/process-runs.md (new clients/process-runs format, version 1). Changed: AGENTS.md and formats/system/global-context.md (version 3); formats/system/process.md (7), work-layer.md (3) with system/work-layer.md, application-backlog.md (5) with its record, external-systems.md (4) with its record, question-journal.md (3) with its record; formats/clients/decision-log.md (5, Source issue #<n>, Areas moved in), client.md (5), order-form.md (3); formats/README.md, formats/AGENTS.md; process/README.md, process/AGENTS.md; clients/AGENTS.md, clients/README.md; skills review-open-issues (log and review modes), setup-client, report-client-status, find-next-steps, remove-user, setup-application (names the Client Issues project), improve-process, review-question-journal, train-me, and .agents/skills/README.md; scripts/check.py (process-runs lints, issue sources, work-layer project field, stale open-items rule, Done/Cancelled plan paths no longer checked), scripts/sync-github.py (mirrors runs from process-runs.md, never touches client issues), scripts/tests/test_check.py, scripts/README.md; docs/build-any-ai-application.md. The fresh-context review fixed nine misses (help exit code, extra tests, Gap in log mode, remove-user, train-me, the skills README, label derivation, the clients AGENTS pointer, the docs tree). Known limit left as is: check.py --staged reports a file edited twice on the same day by the same operator, because its updated header cannot change.

# APP-0019
## Title
update-client-engagement: pauses and exits on the record, with an Engagement Status, a Pause record that forces a decision at its resume date, an Exit record with the client's stated reason, and every save concession a decision

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Put pauses and exits on the record. A client can be paused under recorded terms that force a decision at the resume date. Every exit records who initiated it, the client's stated reason from a fixed list, and the real last day of service. Every concession offered to keep a client is recorded as a decision. Source: the maintenance application's APP-0111.

### Problem and Trigger
Pauses are agreed case by case with no record of their terms or end. Exits record no stated reason and no real last day of service, and concessions offered to keep a client go untracked, so no one can see why clients leave and paused accounts drift with no decision. `client.md` has no status field, no skill pauses or exits a client, and retiring a client folder is a by-hand step in `clients/AGENTS.md` with a free-text `ARCHIVED.md`. It affects every account owner, and anyone later asked about a former or paused client.

### Desired Outcome
A new skill, `update-client-engagement`, with modes `pause`, `resume`, and `exit` and `roles: customer-success-manager, system-administrator`, does three things:
- **Pause.** `client.md` gains a required `## Engagement Status` (`Active` or `Paused`) under `# General Information`, written `Active` by `setup-client`, and a `# Pause` section, `None` unless paused. It holds the start and resume dates, what stops and what continues, the billing position (`Billing Paused`, `Billing Continues`, or `Per Order Form`, never an amount), the client's stated reason, and the decision-log row. While a client is paused, `find-next-steps` does not offer its In Flight steps unless the terms keep them going, open issues continue, and `report-client-status` shows Paused with the resume date. From the resume date, `find-next-steps` offers the owner a decision through `resume`: resume, extend with a new decision row and date, or exit.
- **Exit.** `client.md` gains an `# Exit` section, `None` unless exiting, holding who initiated it (Client or Us), the stated reason from a fixed list (Budget, Results, Changed Needs, Moved In-House, Service Concerns, Other (as stated), No Reason Given), the contractual end date, the real last day of service, and the decision-log row. The skill then archives the folder with an `ARCHIVED.md` giving the stated reason and a row in `archive/README.md`. The operator removes the slug from users through `setup-user`, and confirms the client's Slack and Slack Connect channels are archived and its Drive folder and Gmail label are kept with access removed. The work layer closes an archived client's open GitHub issues with a note that the client was archived, never deleting them.
- **Records and flags.** Every save concession is a decision-log row with Area `Order Form`. A Client Ask more than 10 business days overdue makes `report-client-status` flag a dated notice due, which `pause` drafts in Gmail. The pause and exit notices are Gmail drafts too. A pause never starts automatically.

`check.py` fails a Paused client with an empty `# Pause` and an `# Exit` reason outside the list. Someone checks it by pausing a test client (Paused, its section and decision row, steps not offered, a decision offered at the resume date), exiting one (a complete `# Exit`, the folder archived with a matching reason and inventory row), and recording a concession (its decision row).

### In Scope
- The `update-client-engagement` skill and its three modes.
- `## Engagement Status`, `# Pause`, and `# Exit` in `client.md`, the exit reason list, and the billing positions.
- `find-next-steps` skipping a paused client's steps and offering the resume decision.
- `report-client-status` showing Paused and flagging a dated notice for an ask more than 10 business days overdue.
- Archiving on exit, the external-system exit confirmation, and closing the archived client's issues.
- Save concessions as decision rows.
- The `check.py` rules and their tests.

### Out of Scope
- How a pause is priced.
- Win-back campaigns.
- Back-filling reasons for clients who left before this change.
- Sending any notice.
- Billing amounts.
- A pause process document in `process/`.
- Linting `archive/` folders.

### Mechanisms and Records Affected
`formats/clients/client.md` (a version bump after APP-0016's), `clients/AGENTS.md`, `archive/README.md`, `scripts/check.py` with its tests and `scripts/README.md`, `scripts/sync-github.py` and its tests, a new `.agents/skills/update-client-engagement/SKILL.md` with its row in `.agents/skills/README.md` and a run of `scripts/setup-scripts.py`, `.agents/skills/setup-client/SKILL.md`, `find-next-steps/SKILL.md`, and `report-client-status/SKILL.md`, and `docs/build-any-ai-application.md`. No client folders exist, so no active document needs migrating.

### Constraints
Nothing about a client's reasons is recorded beyond what the client stated; the agent never infers a reason. No amount, payment detail, or invoice number appears in the pause or exit record. A paused client's folder is never moved; only an exit archives. The skill drafts in Gmail and never sends, and takes no action in Slack or Drive itself. Client isolation holds. The fresh-context overlap review found no existing skill that fits as a mode, and the operator confirmed it.

### Why Held
No clients exist yet. It becomes urgent with the first pause or departure.

### Open Points
None

## Refined Requirement
A new skill update-client-engagement (modes pause, resume, exit; roles customer-success-manager and system-administrator). client.md (version 7 to 8) gains ## Engagement Status (Active or Paused) after ## Owner Role, and # Pause and # Exit sections (None unless in use) between # Solution and # Notes. # Pause holds Started, Resumes, Stops, Continues, Continuing Processes, Billing (Billing Paused, Billing Continues, Per Order Form), Stated Reason, and Decision; it returns to None on resume. # Exit holds Initiated By (Client or Us), Stated Reason (Budget, Results, Changed Needs, Moved In-House, Service Concerns, Other (as stated), No Reason Given), Reason Detail, Contract End, Last Day of Service, and Decision. Exit records the section and decision, completes In Flight runs as Client Exited, closes open client issues with a note, has users unassigned through setup-user, confirms external access, and archives the folder with ARCHIVED.md and inventory rows. sync-github.py closes orphaned mirrored issues. find-next-steps skips a paused client's steps except continuing processes and offers the resume decision from the resume date; report-client-status shows Paused and flags a dated notice for an ask more than 10 business days overdue, which client-issues.py remind reports as Notice. Save concessions are decision-log rows with Area Contracted Products (decision-log version 6 to 7). Notices are Gmail drafts, never sent. Decisions J1-J9 in the plan.

## Acceptance Criteria
- check.py passes an Active client with no pause and a Paused client with a complete # Pause; fails a Paused client with # Pause None, an Active client with a # Pause, an unknown exit reason, and a Decision naming a missing row.
- client-issues.py remind shows Notice for an ask more than 10 business days overdue; sync-github.py closes an orphaned mirrored issue.
- update-client-engagement exists with its three modes and the exit order; find-next-steps and report-client-status behave as planned.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0019.md

## Dependencies
- APP-0016
- APP-0018

## Resolution
New skill update-client-engagement (modes pause, resume, exit). client.md v8 gains ## Engagement Status, # Pause, and # Exit with fixed vocabularies; decision-log v7 makes every save concession a Contracted Products row; process-runs v2 allows the Client Exited outcome on exit. check.py validates the engagement records (complete pause while Paused, exit reasons from the list, resolving decision references, no amount or card number); client-issues.py remind flags Notice for an ask more than 10 business days overdue; sync-github.py closes orphaned mirrored issues with a comment. Changed: formats/clients/client.md, decision-log.md, process-runs.md; .agents/skills/update-client-engagement/SKILL.md (new), setup-client, find-next-steps, report-client-status, .agents/skills/README.md; clients/AGENTS.md, clients/README.md, archive/README.md; scripts/check.py, client-issues.py, sync-github.py, tests, scripts/README.md; docs/build-any-ai-application.md. The fresh-context review fixed seven gaps: an empty status check, missing tests, the issue-closing wording, a concession-amount contradiction, a find-next-steps Never rule, and the docs.

# APP-0020
## Title
train-me practice mode on fictional practice clients, and teaching only what the learner does

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Teach each learner only the actions they take and the decisions they make, and leave out what the system does on its own, except for the System Administrator. Add a practice mode to `train-me` in which a learner runs their role's skills on fictional practice clients, with the agent playing the client, and can reset the practice clients at any time. Source: the maintenance application's APP-0117, APP-0125.

### Problem and Trigger
`train-me` teaches eleven topics to every role, including format concepts (topic 3) and running `check.py` (topic 10), so learners are taught internals the system runs on its own instead of their own actions and decisions. A new user also has no way to practise their role's skills on realistic accounts without touching real client data. It affects every new user and every role change.

### Desired Outcome
`train-me` teaches only the learner's actions and decisions. Checks, scripts, syncs, and scheduled or Automation runs are mentioned only by what they put in front of the learner, and format concepts and verification are taught only to the System Administrator. A full run for a Customer Success Manager mentions no script, check, or format convention, while a System Administrator run still covers them.

Practice mode works like this:
- It is offered at the close of a completed `train-me` run and runs standalone as `train-me practice`, defaulting to the learner's primary role, with any Active role selectable.
- The sequence is worked out at request time, with no stored lesson scripts, from the skills whose `roles` include the role and from each practice client's current state.
- Where a skill needs the client, the agent plays the client in chat, answering only from the practice client's records, with every reply labelled simulated.
- Progress is kept in `tmp/train-me-<email-slug>.md`.
- Practice clients are committed client folders with a reserved `practice-` slug prefix, so every skill works on them unchanged and `check.py` keeps them current with the formats. The template ships two: a newly set-up client with blank fields and open Gap rows, and an established client with closed issues, decision rows, and an order form.
- `train-me practice reset` runs `scripts/reset-practice-clients.py`, which restores only `clients/practice-*` from the last commit.
- A Gmail draft made during practice is a draft only, labelled practice, and never sent. The work layer's sync skips `practice-` clients, so no practice issue reaches GitHub.

### In Scope
- The teach-only-what-the-learner-does rule and the System Administrator exception.
- The practice mode: its two entry points, the live sequence, the simulated client, and the progress record.
- Two fictional practice clients under `clients/practice-*`.
- The reset script and `train-me practice reset`.
- `check.py` rules:
  - a warning when staged changes touch `clients/practice-*` outside an `improve-process` run;
  - an error when a real record or user references a practice slug.
- `find-next-steps` and `report-client-status` working on a practice client only when it is named.
- `sync-github.py` skipping practice clients.
- The rule that an application adds or updates practice clients through `setup-application` or `improve-process` when it adds processes.

### Out of Scope
- Copying, combining, or anonymizing real client data.
- Practice copies of external systems (GitHub projects, Drive folders, Slack channels).
- Sending anything.
- Scoring or certifying a learner, and any new user field.
- Stored per-role lesson scripts.
- A separate reset skill.

### Mechanisms and Records Affected
`.agents/skills/train-me/SKILL.md` and its row in `.agents/skills/README.md`, `.agents/skills/find-next-steps/SKILL.md` and `report-client-status/SKILL.md`, new `clients/practice-*/` folders, `clients/AGENTS.md` and `clients/README.md`, a new `scripts/reset-practice-clients.py`, `scripts/check.py` and `scripts/sync-github.py` with their tests and `scripts/README.md`, and `docs/build-any-ai-application.md` (its descriptions of `train-me`). No format changes and no record to migrate.

### Constraints
No practice record names, copies, or resembles a real client, person, or organization. Practice slugs never enter a user's `## Assigned Clients`, and a practice client never references a real client. Reset touches only `clients/practice-*`. `train-me`'s existing modes and its rule against stored lesson text stand. It never presents a `Manual (Gap)` stage as automated or an Automation stage as hand work. No credential is read or stored.

### Why Held
There are no users to train yet. It becomes urgent when the first new user joins.

### Open Points
None

## Refined Requirement
train-me teaches each learner only their own actions and decisions; format concepts, scripts, and verification only to the System Administrator. A practice mode (train-me practice [role], also offered at the close of a run) derives its sequence live from the role's skills and two committed fictional practice clients (clients/practice-new-client, clients/practice-established-client), with the agent playing the client from their records and labelling replies simulated; progress in tmp/train-me-<email-slug>.md. Practice client issues are served by client-issues.py from a local git-ignored store seeded from scripts/practice-issues/, never GitHub; sync-github.py skips practice clients. scripts/reset-practice-clients.py (train-me practice reset) restores only clients/practice-* and reseeds the store. check.py errors when a user or a real client names a practice slug, exempts practice clients from the account-owner warning, and warns on staged practice changes. find-next-steps and report-client-status use a practice client only when named. Decisions L1-L8 in the plan.

## Acceptance Criteria
- A Customer Success Manager train-me run teaches no script, check, or format convention; a System Administrator run still covers them.
- Both practice clients pass check.py; client-issues.py lists practice issues with no GitHub; sync-github.py mirrors no practice run.
- check.py errors on a user assigned a practice slug and warns on staged practice changes; reset restores only clients/practice-*.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0020.md

## Dependencies
None

## Resolution
train-me now teaches only the learner's own actions and decisions, with format concepts, scripts, and verification for the System Administrator only, and gains practice [role] and practice reset modes. Two fictional practice clients (clients/practice-new-client, clients/practice-established-client with a fictional signed order form PDF) ship with local issue seeds in scripts/practice-issues/. client-issues.py serves practice slugs from a git-ignored local store; sync-github.py skips them; the new scripts/reset-practice-clients.py restores only committed practice folders and reseeds the store. check.py errors when a user or real client names a practice slug, skips only the no-owner warning for practice clients, and warns on staged practice changes. find-next-steps and report-client-status use a practice client only when named. Changed: .agents/skills/train-me, find-next-steps, report-client-status, setup-application, improve-process, .agents/skills/README.md; clients/AGENTS.md, clients/README.md, clients/practice-*/ (new); scripts/check.py, client-issues.py, sync-github.py, reset-practice-clients.py (new), practice-issues/ (new), tests, scripts/README.md; docs/build-any-ai-application.md. The template has no client process yet, so practice clients have no in-flight runs; the catalog is empty, so the practice product line is None with a Gap. The fresh-context review fixed ten gaps, including the System Administrator topics, refusals, practice Gaps, and the owner-role check.

# APP-0021
## Title
setup-my-account: rename setup-my-integrations, add per-system User Setup steps and Google Calendar booking links, and make sure every recurring duty is scheduled, re-runnable at any time

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Rename `setup-my-integrations` to `setup-my-account` and extend it. It covers service-specific and role-specific setup steps in each external system, records what those steps produce (for Google Calendar, booking pages of 15 minutes, 30 minutes, and one hour) in the user's record, and guides the user through scheduling every recurring duty their role owns, so it runs on a guaranteed basis. It can be run at any time, checking first and fixing only what is missing. Source: the maintenance application's APP-0122, APP-0123.

### Problem and Trigger
A user's setup stops at connecting accounts. Nothing walks them through the per-system steps their role needs, such as the Google Calendar booking pages that `system/external-systems.md` makes the default for appointment links (APP-0014), and nothing records the result. Nothing makes sure every recurring duty their role owns is actually scheduled, and the skill cannot be re-run to check an existing setup. Appointment links are improvised and recurring work depends on memory. It affects every user.

### Desired Outcome
`setup-my-integrations` is `setup-my-account` everywhere, with no alias.
- **User Setup steps.** Every record in `system/external-systems.md` has a `## User Setup` table (`Step | Roles | Check | Fills`; Roles is `All` or role slugs, and Fills is the `system/users.md` field filled, or `—`). `google-calendar` carries the 15, 30, and 60 minute booking-page step. The other shipped records' steps are drafted in implementation and confirmed in the plan dialog.
- **Booking links.** Each user record has `## Booking Links`, three lines labelled `15`, `30`, and `60`, each a Google Calendar booking page URL or `None`. `check.py` warns on an Active user with a missing link and errors on a link that is not a Google Calendar booking page.
- **Check first, run any time.** Every run first checks each due system's connection, each User Setup step due for the user's role and the field it fills, and each scheduled task they owe. It then walks only through what is missing or wrong, or says in one line that the account is fully set up.
- **Scheduling stage.** The skill lists every `Automation: Recurring` stage in processes the user's role supervises, and each Management process their role owns, at its default cadence. It walks the user through creating each as a scheduled task in the agent environment, at the default time unless they change it, then lists their live scheduled tasks against the required ones. It ends only when each is present or each declined one is named in the report.
- **No questions in a scheduled run.** A scheduled run never asks: where its skill would ask, it skips that client and records why. A Management review that needs the operator is scheduled as a reminder to run it.

Someone checks it by running `setup-my-account` for a new user (booking links recorded, tasks created), then again (one line: fully set up), then after deleting one task (only that task offered).

### In Scope
- The rename and every reference outside history.
- The `## User Setup` section with its migration of the seven shipped records.
- The `## Booking Links` field and its checks.
- The check-first behaviour.
- The scheduling stage and its closing check.
- The no-questions rule for scheduled runs.

### Out of Scope
- A per-skill `run:` flag (schedules stay on Automation stages).
- Booking pages in any tool other than Google Calendar.
- Which booking length a skill offers, and an email footer.
- Client calendars.
- Scheduling outside the agent environment's scheduled tasks.
- Storing any credential.

### Mechanisms and Records Affected
- **Skill:** the renamed `.agents/skills/setup-my-account/` and its `.claude/skills` link through `scripts/setup-scripts.py`, and `.agents/skills/README.md`.
- **Formats and records:** `formats/system/external-systems.md` (version 3 to 4) and the seven records in `system/external-systems.md`; `formats/system/users.md` (version 2 to 3) and `system/users.md` (empty today).
- **Scripts:** `scripts/check.py`, its tests, and `scripts/README.md`.
- **References:** `README.md`, `.agents/skills/train-me/SKILL.md`, `setup-application/SKILL.md`, `setup-user/SKILL.md`, `docs/build-any-ai-application.md`, and `process/README.md` if it describes scheduling.

### Constraints
No credential, token, or secret is recorded; booking links are public URLs. History rows keep the old skill name. APP-0009's rules stand: a proactive run's result lands as a proposed change for review. `setup-my-account` never performs shared administration, which stays with `setup-application`.

### Why Held
No users are recorded yet. It becomes urgent when the first users connect their accounts.

### Open Points
None

## Refined Requirement
Rename setup-my-integrations to setup-my-account everywhere outside history, with a check.py stale-name rule. external-systems v5 adds ## User Setup (Step | Roles | Check | Fills) to every record, with the seven shipped records' steps from the plan (K3). users v3 adds ## Booking Links (15, 30, 60; Google Calendar booking pages or None); check.py warns on a due user's missing link and errors on a non-booking-page URL. The skill checks first and walks only what is missing; it schedules every Recurring stage the user's role supervises and a reminder for each Management process the role owns, at 09:00 local on the default cadence, named <repository folder>: <Process Name> — <Stage or reminder>. A scheduled run never asks: it skips the client and records why (process format rule). Decisions K1-K8 in the plan.

## Acceptance Criteria
- No reference to setup-my-integrations remains outside history; check.py errors on one.
- Every external-system record has a valid ## User Setup; check.py errors on a bad Roles or Fills value.
- check.py warns on a due Active user's missing booking link and errors on a non-booking-page URL.
- setup-my-account checks first, walks only what is missing, schedules the required tasks by name, and reports declined ones.
- The no-questions rule is in the process format and every scheduled task's prompt.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0021.md

## Dependencies
None

## Resolution
setup-my-integrations is renamed setup-my-account and rewritten: it checks first and walks only what is missing (connections, User Setup steps, Booking Links, scheduled tasks for Recurring stages the role supervises and reminders for Management processes it owns, named and timed by default), and scheduled runs never ask. external-systems v5 adds ## User Setup to all seven records; users v3 adds ## Booking Links; process format v8 adds the no-questions rule (skip reasons go in the proposed change); process/management.md v2 notes the reminder. check.py validates User Setup (Active roles, users fields), Booking Links (Google Calendar booking pages; WARN when a due user lacks one), and the stale name outside history. Changed: formats/system/external-systems.md, users.md, process.md; system/external-systems.md, users.md; process/management.md, process/README.md; .agents/skills/setup-my-account/ (renamed), setup-user, setup-application, train-me, .agents/skills/README.md; scripts/check.py, tests, scripts/README.md; README.md; docs/build-any-ai-application.md. The fresh-context review fixed eight gaps: the users header date, the management reminder rule, Active-role checks, missing tests, never scheduling On-Demand and On Trigger stages, the scripts README, and where an all-skipped run's reasons go.

# APP-0022
## Title
Signed order forms stored as signed and translated into contracted-services.md product line items, on a one-file-per-product catalog under system/products

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-09

## Request
### Statement
Keep copies of the signed order forms currently in effect in the client folder, and separately model a `contracted-services.md` that translates them into the client's current, contracted set of services across every in-effect order form, each line mapped to a specific product in a catalog under `system/products`. Use the maintenance application's `clients/contracted-services` and `system/product` formats as the baseline. Source: the maintenance application's APP-0016.

### Problem and Trigger
`formats/clients/order-form.md` (version 2) records one order with one Order Number, Term End, and Renewal. A client with several signed forms in force, or a change order on top of a first sale, cannot be recorded. The signed form and the obligation it creates are mixed in one record. A contractual ceiling cannot be told apart from the agreed cadence, and a product missing from the catalog lands in Notes. The catalog is one file, `system/products-and-services.md`, so a product cannot be referenced or retired on its own. It affects every client with more than one signed form, and every delivery check.

### Desired Outcome
- **Signed forms stored.** Each signed order form is stored as signed at `clients/<slug>/order-forms/<YYYY-MM-DD>-<order-number-slug>.pdf` (the date is its Signed Date), never edited. When it shows a card or bank number, only those numbers are redacted in the stored copy and its row is marked `Redacted`.
- **Contracted services.** A new format, `clients/contracted-services` version 1, replaces `clients/order-form`. `contracted-services.md` is the sum of every In Force form; where two forms cover the same item, the later form governs. It holds:
  - `# Order Forms`: `Order Number | Mode | Status | Signed Date | Effective Date | Term End | Renewal | Notice Days | Signed PDF | SHA-256`. Mode is New Sale, Renewal, or Change Order. Status is In Force or Superseded. Rows and PDFs are never removed.
  - `# Parties`: Customer Legal Name, and Customer Signatory of the latest In Force form.
  - `# Line Items`: `Product or Service | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Notes | Starts | Order Number`. Product or Service is the exact Name of a product in `system/products/` (or `system/products/archive/` for one the signed form named and since retired). Specification is the signed form's wording. A bundled form line is split into one row per product. Ceiling is the contractual maximum per Frequency, or `—` when it equals Quantity. Starts is `Effective Date` or a date. Order Number names an In Force form.
  - `# Commercial Terms`: Currency, Billing Contact, Payment Terms, and Discounts and Adjustments, attributed by Order Number when more than one form is in force.
  - `# Notes`.
- **Owed work is a product.** Form wording that matches no product becomes a product through `update-product`. Until then it is an Open Issue Gap row with Area `Contracted Services`, never Notes.
- **Product catalog.** `system/products/<slug>.md`, one product per file, uses a new format `system/product` version 1. It replaces `system/products-and-services`, and the empty record is moved to the archive, not deleted. Each file holds `# <Name>`, Slug, Description (client-facing), Pricing Model, Pricing Unit, Standard Price (`<amount> <ISO currency> <Frequency>`, `None`, or marked ` (placeholder)`), Deliverables (`Item | Frequency | Quantity | Definition`, where an Item in backticks bundles another product), Client Responsibilities, Service Limits, Exclusions, Onboarding (the process or stage a purchase starts, or `None`), and Internal Notes. A retired product moves to `system/products/archive/` and is never deleted. Names and slugs are unique across both folders.
- **External systems.** The `google-drive` record names one exception: a signed order form is stored in the client folder, and the client's Drive folder keeps the filed copy under `Order Forms/`, matching its SHA-256. The stored PDF is the one Google Docs eSignature produced.
- **Checks.** `check.py` enforces the tables and vocabularies, product resolution, In Force Order Numbers, Ceiling not below Quantity, Signed PDF existence and SHA-256, and no card or bank number in the Markdown.

Someone checks it by writing a test client with two signed forms (a New Sale and a Change Order that overrides one line), seeing `contracted-services.md` list the combined current lines each naming a catalog product and its form, and seeing `check.py` pass. An unknown product, a ceiling below quantity, a missing PDF, or a wrong hash each fails.

### In Scope
- Stored signed forms and the redaction rule.
- The `clients/contracted-services` format and its checks.
- The `system/product` format, the `system/products/` and `system/products/archive/` folders, and retiring both old formats.
- The missing-product route through `update-product` and a Gap row.
- The `google-drive` exception.

### Out of Scope
- Sections and rules specific to the baseline's business: Monthly Deliverables, Standing Services, Readiness Criteria and On Readiness starts, Deferred Billing, Bills From, Prepaid, Content Plan Length, Media Strategy, Tactical Controls, Publication Plan, Delivery Variances, add-ons, and selling a single item of a product.
- Product Category, Default Discounts, Hours, Delivery Weeks, and Role Split on products.
- Drafting, generating, or sending an order form or its signature request; sending stays a manual step a person approves.
- Pricing decisions and change orders themselves.
- Any particular product for the catalog.

### Mechanisms and Records Affected
- **Formats:** new `formats/clients/contracted-services.md` and `formats/system/product.md`; `formats/clients/order-form.md` and `formats/system/products-and-services.md` retired; `formats/README.md`.
- **Records:** `system/products/` (with `system/products/archive/`), the empty `system/products-and-services.md` moved to the archive, and the `google-drive` record in `system/external-systems.md`.
- **Scripts:** `scripts/check.py`, its tests, and `scripts/README.md`.
- **Skills and inventories:** `.agents/skills/setup-client/SKILL.md`, `update-product/SKILL.md`, `setup-application/SKILL.md`, and `.agents/skills/README.md`.
- **Docs:** `clients/AGENTS.md`, `system/AGENTS.md`, `system/README.md`, and `docs/build-any-ai-application.md`.

No client folders exist, so no client document needs migrating.

### Constraints
The signed form always wins over any other source. A stored form is never edited beyond redacting a card or bank number. No card or bank number enters any Markdown file. No staff member is named in a client folder. Drive copies sit only in this client's own folder. No price, term, or quantity is invented. Catalog files hold no client facts. A catalog item is never deleted.

### Why Held
No clients exist yet. It becomes urgent with the first client who signs a second order form.

### Open Points
None

## Refined Requirement
Order forms exist in the repository only as signed PDFs at clients/<slug>/order-forms/<YYYY-MM-DD>-<name>.pdf, stored as signed (no redaction), never edited, renamed, or deleted, with no Markdown equivalent. An optional clients/<slug>/contracted-products.md (format clients/contracted-products version 1) holds # Contracted Products (Product | Specification | Quantity | Ceiling | Unit | Unit Price | Frequency | Starts | Ends | Renewal | Notice Days | Source), # Ended Products (the same plus Ended | Ended By), and # Notes, translated from the PDFs by a new skill update-contracted-products (roles sales and customer-success-manager), which opens a Gap client issue with Area Contracted Products for a product missing from the catalog or a term the PDF does not state. What a client buys is a product everywhere: the decision-log Area Order Form becomes Contracted Products, and products-and-services wording becomes products. The catalog is one file per product at system/products/<slug>.md (format system/product version 1, with Pricing Models and Frequencies and no Status) listed in system/products/README.md; a retired product moves to archive/products/<slug>.md. The clients/order-form and system/products-and-services formats are retired. Decisions G1-G11 in the plan.

## Acceptance Criteria
- A test client with two signed PDFs, where the second replaces one line, passes check.py with the replaced line under Ended Products.
- check.py fails on an unknown product, a Ceiling below Quantity, a missing cited PDF, an uncited PDF, a bad Renewal, a card number in the Markdown, and with --staged a modified or deleted stored PDF.
- Product files are checked: slug equals filename, names and slugs unique across system/products/ and archive/products/, README inventory matches.
- update-product writes one file per product and retires by moving to archive/products/; update-contracted-products exists with its roles and the Gap route; setup-client hands signed PDFs to it.
- No live file outside history names order-form.md, products-and-services.md, or Area Order Form.
- setup-scripts.py --check, check.py --all, and run-tests.py --full pass.

## Plan
tmp/backlog-plan-APP-0022-final.md

## Dependencies
None

## Resolution
Signed order forms are stored only as PDFs in clients/<slug>/order-forms/, as signed, with no Markdown copy and no redaction; contracted-products.md (new clients/contracted-products format, version 1) holds the current and ended product lines, each citing its PDF; the catalog is one file per product (new system/product format, version 1) under system/products/, with retired products moved to archive/products/. Retired: the clients/order-form and system/products-and-services formats. Changed: AGENTS.md (scope wording); formats/clients/decision-log.md (6, Area Contracted Products), client.md (6), formats/system/work-layer.md (4) with system/work-layer.md; formats/README.md; system/products/README.md (new), system/README.md, system/AGENTS.md, system/user-roles.md, system/external-systems.md (google-drive exception); archive/README.md; clients/AGENTS.md, clients/README.md; skills update-contracted-products (new), update-product, setup-client, setup-application, and .agents/skills/README.md; scripts/check.py (product catalog and contracted-products lints, PDF citation, --staged protection of stored PDFs, stale order-form references), scripts/tests/test_check.py, scripts/README.md; docs/build-any-ai-application.md. The overlap review renamed the skill from record-order-form to update-contracted-products (operator approved). The fresh-context review fixed seven wording gaps and added five tests.

# APP-0023
## Title
Renewal notices from contracted products, with no amounts
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Tell the client before any auto-renewal and before a line simply ends, from what `contracted-products.md` already records, without ever handling an amount. Source: maintenance's APP-0110.
### Problem and Trigger
`contracted-products.md` records each line's Ends, Renewal, and Notice Days. Nothing reads them, so a notice window can pass unseen: a line auto-renews without the client being told, or ends without anyone noticing. This affects every account owner.
### Desired Outcome
- `report-client-status` flags each `# Contracted Products` line whose notice deadline (Ends minus Notice Days) falls within the next 30 days or has passed, and each line whose Ends date is within 30 days and does not auto-renew.
- A new `notice` mode of `update-contracted-products` drafts one Gmail notice to the client in the client's thread, never sent. The notice names the line, its Ends date, and what happens next (renews or ends). It records the draft with an open `Client Ask` whose Due is the notice deadline.
- How to check: give a test client an Auto-Renew line inside its window and an expiring line. Run `report-client-status` and see both flagged. Run the `notice` mode and see the draft and the ask.
### In Scope
- The two flags in `report-client-status`.
- The `notice` mode and its Client Ask.
- A note in `formats/clients/contracted-products.md` that fees and terms change only through a newly signed order form.
### Out of Scope
- A billing calendar or any email to finance.
- Prepaid balances.
- Invoicing, collections, and amounts of any kind.
- Approval of third-party costs.
- Sending any notice.
### Mechanisms and Records Affected
- `.agents/skills/report-client-status/SKILL.md` and `.agents/skills/update-contracted-products/SKILL.md`, with the `.agents/skills/README.md` row.
- `formats/clients/contracted-products.md` (a wording change with a version bump).
- `docs/build-any-ai-application.md`.
### Constraints
- No amount appears in a draft, an issue, or a report flag.
- Client isolation holds.
- `update-contracted-products` stays the only writer of `contracted-products.md`, and the `notice` mode writes nothing to it.
### Why Held
No clients have signed order forms yet. It becomes urgent with the first renewal window.
### Open Points
None
## Refined Requirement
report-client-status adds a Renewal Notices part that flags, with no amount, each # Contracted Products line whose notice deadline (Ends minus Notice Days) falls within the next 30 days or has passed while Ends is still ahead, and each line whose Ends is within 30 days and whose Renewal is not Auto-Renew; a line with None in Ends, Renewal, or Notice Days is listed as unknown. update-contracted-products gains modes: record (the default, today's work from a signed PDF) and notice. For one flagged line, notice drafts one Gmail notice in the client's existing thread, under the client's label and never sent. The notice names the line by product and Specification, its Ends date, and what happens next, and carries no amount. It then opens a Client Ask (Area Contracted Products) unless one already covers the line. The ask's Due is the notice deadline, or today when that has passed, and its Default is what the contract does without action. The mode writes nothing to contracted-products.md. formats/clients/contracted-products.md version 3 states that fees and terms change only through a newly signed order form; the practice client migrates.
## Acceptance Criteria
- report-client-status flags an Auto-Renew line inside its notice window and a non-renewing line ending within 30 days, with no amount.
- The notice mode drafts an unsent Gmail notice with no amount, opens a Client Ask whose Due is the notice deadline, and writes nothing to contracted-products.md.
- The format states that fees and terms change only through a newly signed order form, and the practice file is migrated.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). formats/clients/contracted-products.md version 3 with the practice client migrated; report-client-status Renewal Notices; update-contracted-products record and notice modes; skills README rows; docs.
## Dependencies
None
## Resolution
Done 2026-12-10. report-client-status gains a Renewal Notices part. It flags each contracted line whose notice deadline (Ends minus Notice Days) is within 30 days or has passed while Ends is ahead, and each non-Auto-Renew line ending within 30 days; lines with None in Ends, Renewal, or Notice Days are listed as unknown. No amount is shown, and the skill stays read-only. update-contracted-products gains modes record (the default) and notice. Notice drafts one unsent Gmail notice in the client's thread and label, with no amount, and opens a Client Ask (Area Contracted Products) unless one covers the line. The ask's Due is the notice deadline, or today once it has passed, and its Default is what the contract does at Ends. Notice writes nothing to contracted-products.md. formats/clients/contracted-products.md moves to version 3, stating that fees and terms change only through a newly signed order form, and the practice client is migrated. Changed: formats/clients/contracted-products.md; clients/practice-established-client/contracted-products.md; .agents/skills/report-client-status/SKILL.md, .agents/skills/update-contracted-products/SKILL.md, .agents/skills/README.md; scripts/tests/test_check.py; docs/build-any-ai-application.md. The fresh-context review made the flag edges explicit, added notice-mode stops and graduation, separated the notice ask from the signature ask, and added a version-mismatch test.

# APP-0024
## Title
process-meeting-notes: a follow-up draft and routed outcomes after any call, for every role
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
After a client or external call, find the meeting, read its Meet transcript (or the Meet notes, or a pasted transcript), draft an organized follow-up in Gmail, and route what was decided or asked. Any role can use it. Source: maintenance's APP-0115 and APP-0128.
### Problem and Trigger
Calls end with no standard follow-up. Their decisions and asks reach the repository only if someone remembers to log them. Meet guidance says a decision that exists only in a transcript does not exist, but no skill carries one out of the call. This affects every role that talks to clients.
### Desired Outcome
- A new skill, `process-meeting-notes`, with roles `system-administrator`, `sales`, and `customer-success-manager` (every role the template ships).
- It finds the completed meeting on the user's Google Calendar (the one the user names, or the latest call with an external attendee) and shows it in one line for confirmation.
- It reads the Meet transcript Google Doc. If there is none, it reads the Meet (Gemini) notes, marked as notes rather than the client's words. If there is neither, it asks for a paste.
- It drafts one follow-up in the existing Gmail thread, filed under the client's label, with these parts: an opener, What we heard, Where we landed, Next steps (each with an owner and a date), and the close. It is never sent.
- For a call with an assigned client, it hands asks, gaps, and client issues to `review-open-issues` `log` mode, and proposes decision rows that pass the significance test. A call with no client gets only the follow-up draft.
- Transcripts and notes are linked, never copied, into the repository.
- How to check: after a recorded test call, the skill names the call, drafts the follow-up, and lists the routed items. With the transcript removed it uses the notes. With neither, it asks for a paste.
### In Scope
- The new skill (on demand), its fallbacks, the follow-up format, and the hand-off to `review-open-issues`.
- Its `.agents/skills/README.md` row.
### Out of Scope
- A scheduled or watching mode.
- Storing transcripts or recordings in the repository.
- Calls recorded outside Google Meet.
- Sending the draft.
### Mechanisms and Records Affected
- The new `.agents/skills/process-meeting-notes/SKILL.md`, `.agents/skills/README.md`, and a run of `scripts/setup-scripts.py`.
- `docs/build-any-ai-application.md`.
- No format change.
### Constraints
- It reads only the user's own calendar and only folders for the user's own assigned clients.
- Every decision row passes the decision-log significance test.
- Client isolation holds.
- No contact detail goes into an issue.
- The overlap review found that `review-open-issues` `log` covers the routing but not every role or non-client calls, so a new skill hands off to it rather than repeating it.
### Why Held
No users or clients yet. It becomes urgent with the first client call.
### Open Points
None
## Refined Requirement
A new on-demand skill, process-meeting-notes (roles system-administrator, sales, customer-success-manager). It finds the completed meeting on the user's own Google Calendar (the one named, or the latest call with an external attendee) and confirms it in one line. It matches attendees only against the user's assigned clients. It reads the Meet transcript; failing that, the Meet notes, marked as notes; failing that, a paste. Each is linked, never copied. It drafts one unsent follow-up in the existing Gmail thread under the client's label, in the parts opener, What we heard, Where we landed, Next steps (owner and date), and close. For an assigned client it hands asks, gaps, and issues to review-open-issues log mode, and proposes decision rows that pass the significance test, written on confirmation. Any other call gets the draft only. The google-meet guidance names the skill as the route out of a transcript.
## Acceptance Criteria
- The skill exists with the three roles, a README row, and a symlink.
- It confirms the call, falls back from transcript to notes to paste, and drafts the five-part follow-up unsent in the thread.
- For an assigned client it routes through review-open-issues log and proposes significance-tested decision rows. A non-client call gets only the draft.
- Transcripts are linked, not copied.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). New .agents/skills/process-meeting-notes/SKILL.md, a skills README row, setup-scripts.py, google-meet guidance in system/external-systems.md, and a docs tree line. No format change.
## Dependencies
None
## Resolution
Done 2026-12-10. New on-demand skill process-meeting-notes (roles system-administrator, sales, customer-success-manager). It confirms the call from the user's own Google Calendar, and matches attendees only against the user's assigned clients, letting the user pick when several match. It reads the Meet transcript, then the Meet notes (marked as notes), then a paste, linking and never copying them. It drafts one unsent five-part follow-up (opener, What we heard, Where we landed, Next steps with owner and date, close) in the existing Gmail thread, saved only after the user confirms it. For an assigned client it hands asks, gaps, and issues by slug and link to review-open-issues log; a user without the customer-success-manager role passes them to the client's assigned Customer Success Manager instead. It writes the significance-tested decision rows the user confirms. Other calls get the draft only. Changed: .agents/skills/process-meeting-notes/SKILL.md (new), .claude/skills/process-meeting-notes, .agents/skills/README.md, system/external-systems.md (google-meet), docs/build-any-ai-application.md. The fresh-context review wrote its plan from the row alone, then fixed the decision-row Source, client matching, draft timing, and the hand-off content.

# APP-0025
## Title
Client deliverables as PDFs in the client's Drive, in YYYY-MM month folders
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Anything built to deliver to a client is built natively, exported as a PDF to the client's own Drive folder, and sent from a Gmail draft as an attachment or a Drive share. Every month subfolder, in the repository and in Drive, is named `YYYY-MM`. Source: maintenance's APP-0105.
### Problem and Trigger
There is no rule for how a client deliverable leaves the system, so a Claude artifact or a chat answer can end up being the delivery, and month folders get named ad hoc. This affects everyone who sends a client a report or deck.
### Desired Outcome
- A client delivery rule in root `AGENTS.md`: a client deliverable is a PDF in the client's Drive folder, sent through a Gmail draft and never by the agent. A Claude artifact is a working view, never the delivery itself.
- A month folder rule: every month subfolder is named `YYYY-MM`.
- The `google-drive` guidance in `system/external-systems.md` gives the client folder layout: `Reports/YYYY-MM/`, `Presentations/YYYY-MM/`, and `Order Forms/`.
- `report-client-status` offers to export its report as a PDF to `Reports/YYYY-MM/` with a Gmail draft.
- How to check: read both rules in `AGENTS.md` and the Drive guidance. Run `report-client-status` for a test client and accept the export: the PDF lands in `Reports/YYYY-MM/` and the draft attaches or links it.
### In Scope
- The two rules.
- The Drive layout.
- The `report-client-status` export.
### Out of Scope
- Moving or renaming existing Drive files.
- Sending anything.
- Deliverables of processes an application adds later, which follow the rule when they are built.
### Mechanisms and Records Affected
- Root `AGENTS.md` (version bump).
- `system/external-systems.md` (`google-drive`).
- `.agents/skills/report-client-status/SKILL.md` with its README row.
- `docs/build-any-ai-application.md`.
### Constraints
- The agent never sends.
- One client's Drive folder never holds another client's file.
- `report-client-status` still never changes a governed file.
### Why Held
No clients yet.
### Open Points
None
## Refined Requirement
Root AGENTS.md # Every File gains two rules. A client deliverable is a PDF exported to the client's own Google Drive folder and sent through a Gmail draft (attachment or Drive share) that a person sends, never the agent; a Claude artifact or chat answer is a working view, never the delivery. Every month subfolder, in the repository and in Drive, is named YYYY-MM. formats/system/global-context.md allows the root version line to change only with that format's version, and the rules fit # Every File, so the version stays 3. The google-drive guidance sets the client folder layout Reports/YYYY-MM/, Presentations/YYYY-MM/, and Order Forms/, inside the client's own folder. report-client-status offers a client-facing subset of its internal overview: work in flight by process and stage, what is waiting on the client with due dates, renewal notices, and recent completions, with no Gaps, Client Issues, findings, issue numbers, or internal notes. The subset is played back, then exported on the operator's word as a PDF to Reports/YYYY-MM/ with an unsent Gmail draft. The skill still changes no governed file.
## Acceptance Criteria
- AGENTS.md holds the client delivery rule and the YYYY-MM month folder rule, and check.py passes.
- The google-drive guidance gives the Reports/YYYY-MM/, Presentations/YYYY-MM/, and Order Forms/ layout.
- report-client-status offers the client-facing PDF export to Reports/YYYY-MM/ with an unsent Gmail draft, and changes no governed file.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). AGENTS.md # Every File rules, with no version change because the format did not change; google-drive guidance; report-client-status export with its README row; docs.
## Dependencies
None
## Resolution
Done 2026-12-10. Root AGENTS.md # Every File gains two rules. A client deliverable is a PDF in the client's own Drive folder, sent from a Gmail draft by a person and never by the agent, and a Claude artifact is a working view, never the delivery. Every month subfolder, in the repository and in Drive, is named YYYY-MM. The version line stays 3, because formats/system/global-context.md changes it only with that format's version and the rules fit an existing section. The google-drive guidance sets the client folder layout Reports/YYYY-MM/, Presentations/YYYY-MM/, and Order Forms/. report-client-status offers a client-facing subset of its internal overview (work in flight, what waits on the client, renewal notices, completions; no Gaps, Client Issues, findings, or issue numbers). The subset is played back and exported on the operator's word as a PDF to Reports/YYYY-MM/ with an unsent Gmail draft; practice clients are never exported, and no governed file changes. Changed: AGENTS.md; system/external-systems.md (google-drive); .agents/skills/report-client-status/SKILL.md, .agents/skills/README.md; docs/build-any-ai-application.md. The fresh-context review added the Reads entries and the practice-client skip in the procedure.

# APP-0026
## Title
report-product-catalog: the product catalog as a browsable internal page
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Render the product catalog as an internal page people can browse: an overview plus one page per product, rebuilt from `system/products/` on each run and republished at one stable URL. Source: maintenance's APP-0135.
### Problem and Trigger
The catalog is one Markdown file per product. Nobody outside the repository can browse it, compare products, or link a colleague to one product's page. This affects Sales and anyone answering "what do we sell?".
### Desired Outcome
- A new read-only skill, `report-product-catalog` (roles `system-administrator`, `sales`, `customer-success-manager`), that builds a private Claude artifact from `system/products/*.md`. It has:
  - a "How the catalog works" page;
  - a Catalog At A Glance list linking every Active product;
  - one page per product with every format field, internal notes marked internal;
  - left navigation and breadcrumbs.
- Each run republishes the same artifact, and its URL is recorded in `system/products/README.md`. `update-product` offers to republish after a change.
- How to check: change a product through `update-product`, accept the republish, open its page, and see the change, with every figure matching the file.
### In Scope
- The skill, the page structure, the stable URL, and the `update-product` offer.
### Out of Scope
- Client-facing catalogs or proposals.
- Editing products.
- Client prices or facts.
- A scheduled run.
- A checked-in generator script.
- A PDF export.
### Mechanisms and Records Affected
- The new `.agents/skills/report-product-catalog/SKILL.md`, `.agents/skills/README.md`, and `scripts/setup-scripts.py`.
- `.agents/skills/update-product/SKILL.md`.
- `system/products/README.md` (the URL line).
- `docs/build-any-ai-application.md`.
### Constraints
- Read-only on the catalog.
- The artifact stays private to the owner until a person shares it.
- No client data.
- Retired products in `archive/products/` are left out.
### Why Held
The catalog is empty in the template. It becomes urgent with the first products.
### Open Points
None
## Refined Requirement
A new read-only skill, report-product-catalog (roles system-administrator, sales, customer-success-manager), builds one private Claude artifact from system/products/*.md. It holds a "How the catalog works" page taken from formats/system/product.md; a Catalog At A Glance list, grouped by Contract Category, linking every current product; and one page per product with every format field in format order, with Price Options, Price Floor, Floor Approver, Onboarding, and Internal Notes marked Internal. Every page has left navigation and breadcrumbs. Each run republishes the same artifact, whose URL is on a "Browsable catalog:" line in system/products/README.md. update-product offers a republish after a change. Retired products and client data are left out; the skill stops on an empty catalog or a product with a check.py error, and asks before publishing a new artifact when the recorded one cannot be republished.
## Acceptance Criteria
- The skill exists with three roles, a README row, and a symlink.
- It builds the four page types from the files with exact values, and the artifact stays private.
- It republishes at the recorded URL and records a new URL on the README line; update-product offers the republish.
- No product file or inventory row changes.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). New .agents/skills/report-product-catalog/SKILL.md, its README row and symlink, the update-product offer, the Browsable catalog line in system/products/README.md, and a docs tree line. No format or script change.
## Dependencies
None
## Resolution
Done 2026-12-10. New read-only skill report-product-catalog (roles system-administrator, sales, customer-success-manager). It builds one private Product Catalog Claude artifact from system/products/*.md with:
- a How the catalog works page from formats/system/product.md;
- a Catalog At A Glance list grouped by Contract Category;
- one page per product with every field in format order, with Price Options, Price Floor, Floor Approver, Onboarding, and Internal Notes marked Internal;
- left navigation and breadcrumbs.
Each run republishes the same artifact, whose URL is on the Browsable catalog line of system/products/README.md, and update-product offers the republish after a change. Retired products and client data are left out. A retired bundled item shows unlinked, and the skill asks before publishing a new artifact when the recorded one cannot be republished. Changed: .agents/skills/report-product-catalog/SKILL.md (new), .claude/skills/report-product-catalog, .agents/skills/README.md, .agents/skills/update-product/SKILL.md, system/products/README.md, docs/build-any-ai-application.md. The fresh-context review handled retired bundled items and the cannot-republish case.

# APP-0027
## Title
Booking links in client email: the right length offered, and a Book time footer
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Every skill that offers a meeting picks 15, 30, or 60 minutes for the moment and links that booking page. Every Gmail draft the system writes to someone outside the organization ends with "Book time: 15 | 30 | Hour", linked to the sender's booking pages. Source: maintenance's APP-0127. This reverses the email-footer exclusion in APP-0021's Out of Scope, as the operator decided on 2026-12-09.
### Problem and Trigger
APP-0021 records each user's three booking links, but no draft uses them, so clients still trade times by email. This affects every external email the system drafts.
### Desired Outcome
- The `gmail` guidance in `system/external-systems.md` holds the footer rule:
  - the footer is the last line after the sign-off, each label linked to the sender's `## Booking Links`, with a plain-text alternative;
  - a length with no link is left out, and there is no footer when the sender has none;
  - internal email and drafts written for the client to send get no footer.
- Each skill that drafts external email follows it: `update-client-owner`, `update-client-engagement`, `process-meeting-notes`, the order form skill, and the renewal `notice` mode. A skill that offers a meeting states the length it chose and why, and the user can switch it.
- `system/external-systems.md` `gmail` gains a User Setup step (Roles `sales`, `customer-success-manager`): put the same line in the Gmail signature.
- How to check: a draft from `update-client-engagement` ends with the footer, and `setup-my-account` lists the signature step.
### In Scope
- The footer rule, the length choice, the skills that draft external email, and the User Setup step.
### Out of Scope
- Creating or storing booking links (APP-0021).
- Internal email.
- Client calendars.
- Sending any draft.
### Mechanisms and Records Affected
- `system/external-systems.md` (`gmail` guidance and User Setup).
- The SKILL.md of each skill that drafts external email.
- `docs/build-any-ai-application.md`.
### Constraints
- Only the sender's own links.
- A booking link is never a credential.
- No change to the users format.
### Why Held
No users have booking links yet.
### Open Points
None
## Refined Requirement
The gmail Coordination Guidance in system/external-systems.md holds the booking footer rule. Every Gmail draft the system writes to someone outside the organization ends, as its last line after the sign-off, with "Book time: 15 | 30 | Hour", each label linked to the sender's own ## Booking Links, with a plain-text alternative. A length with no link is left out, and there is no footer when the sender has none. Internal email and drafts written for the client to send get no footer. The guidance also holds the meeting-length rule: a draft that offers a meeting picks 15, 30, or 60 minutes for the moment, links that page, and tells the user the length chosen and why, so they can switch it. Each skill that drafts external email names the rule: update-client-owner, update-client-engagement, process-meeting-notes, setup-order-form, the update-contracted-products notice mode, review-open-issues, and the report-client-status client export. The gmail record gains a User Setup step for sales and customer-success-manager to put the footer in the Gmail signature, which setup-my-account walks like any User Setup step. This reverses APP-0021's out-of-scope footer, as the operator decided on 2026-12-09; the users format does not change.
## Acceptance Criteria
- The gmail guidance holds the footer rule and the meeting-length rule.
- Every skill that drafts external email names the footer rule, and a draft that offers a meeting states its length.
- The gmail User Setup lists the signature step for sales and customer-success-manager.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). gmail guidance and User Setup step in system/external-systems.md; one footer line in each external-drafting skill; docs line. No format change.
## Dependencies
- APP-0021
- APP-0023
- APP-0024
- APP-0029
## Resolution
Done 2026-12-10. The gmail Coordination Guidance in system/external-systems.md holds the booking footer rule: "Book time: 15 | 30 | Hour" as the last line after the sign-off, linked to the sender's own Booking Links, with a plain-text form; missing lengths are dropped, there is no footer without links, and internal or client-sent drafts get none. It also holds the meeting-length rule: pick 15, 30, or 60 minutes, link that page, and tell the user why. update-client-owner, update-client-engagement, process-meeting-notes, setup-order-form, the update-contracted-products notice mode, review-open-issues, and the report-client-status client export each name the rule. The gmail record gains a User Setup step for sales and customer-success-manager to put the footer in the Gmail signature, which setup-my-account walks after the booking-page step. This reverses APP-0021's out-of-scope footer as the operator decided on 2026-12-09; no format changed. Changed: system/external-systems.md; the seven skills above and .agents/skills/setup-my-account/SKILL.md; docs/build-any-ai-application.md. The fresh-context review moved the signature step after the booking pages exist.

# APP-0028
## Title
Price options and a price floor on each product
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Each product can carry a short menu of approved price options and one floor. A price below the floor needs written approval from a named role, recorded as a decision. Source: maintenance's APP-0071.
### Problem and Trigger
A product has one Standard Price. Some deals need a concession, and nothing says which prices are pre-approved or how low Sales may go, so concessions are improvised. This affects Sales and anyone drafting an order form.
### Desired Outcome
- `formats/system/product.md` (a version bump) adds three fields after `## Standard Price`:
  - `## Price Options`: `None`, or a table `Label | Price` using the Standard Price syntax;
  - `## Price Floor`: one price line, or `None`;
  - `## Floor Approver`: an Active role slug, or `None`.
- `update-product` interviews for these fields. `check.py` validates them: options at or above the floor, and an approver whenever there is a floor.
- The order form skill (APP-0029) offers the options. It accepts a price at or above the floor with a decision row (Area `Contracted Products`). It refuses a price below the floor until the Floor Approver role approves it, recorded as a decision row naming that approval.
- How to check: give a test product options and a floor. Draft an order form at an option and below the floor, and see the second refused until approved.
### In Scope
- The three fields, their checks and tests, the `update-product` interview, and the approval path.
### Out of Scope
- Changing signed order forms.
- Discount schedules or term-based pricing.
- Any client price in the catalog.
### Mechanisms and Records Affected
- `formats/system/product.md` (version bump).
- `system/products/` (no products to migrate in the template).
- `.agents/skills/update-product/SKILL.md`.
- `scripts/check.py`, its tests, and `scripts/README.md`.
- `docs/build-any-ai-application.md`.
### Constraints
- The catalog holds list prices only.
- A concession is always a decision row.
- No client fact goes into `system/`.
### Why Held
The catalog is empty in the template.
### Open Points
None
## Refined Requirement
formats/system/product.md moves to version 2 with three fields right after ## Standard Price: ## Price Options (None, or a Label | Price table whose Price uses the Standard Price syntax without the placeholder marker), ## Price Floor (one price line in that syntax, or None), and ## Floor Approver (the slug of an Active role in system/user-roles.md, or None). The catalog still holds list prices only. check.py validates the price syntax; that every option and the floor share one currency and Frequency, matching a set Standard Price; that every option and a set Standard Price are at or above the floor; that there is a Floor Approver exactly when there is a floor; and that labels are unique and pipe-free. The product format states the approval path: an order-form price at or above the floor is a decision row (Area Contracted Products) in the client's decision-log.md, and a price below it is refused until a user holding the Floor Approver role approves it in so many words, recorded as a decision row naming that approval. The order form skill that applies it is APP-0029. update-product interviews for the three fields, and they are never published to the Trust Center.
## Acceptance Criteria
- A test product with options and a floor passes check.py; an option below the floor, a floor without an approver, and an approver that is not an Active role each fail with a clear error.
- The product format states the approval path for a price at or above the floor and below it.
- update-product asks for the three fields.
- The Trust Center never shows the three fields.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). formats/system/product.md version 2 (body, field rules, approval rule, checks; no active products to migrate); update-product interview and Never lines; update-legal-documents Never line; check.py fields, version, and validations with tests; a publish test that the three fields stay unpublished; scripts/README.md; docs where product fields are listed.
## Dependencies
None
## Resolution
Done 2026-12-10. formats/system/product.md moves to version 2 with ## Price Options (a Label | Price table or None), ## Price Floor, and ## Floor Approver (an Active role slug, required exactly when there is a floor) after ## Standard Price. check.py checks the price syntax with no placeholder, that every option, the floor, and a set Standard Price share one currency and Frequency, that nothing is below the floor, that labels are unique and pipe-free, and the approver rule. The format's approval path: any order-form price other than the Standard Price, an option included, is a decision row with Area Contracted Products, and a price below the floor is refused until a user holding the Floor Approver role approves it in so many words, recorded as a decision row naming the approver. APP-0029's order form skill applies it. update-product interviews for the three fields and checks the gate, and none of the three fields is ever published to the Trust Center. No active products needed migrating. Changed: formats/system/product.md; system/external-systems.md; .agents/skills/update-product/SKILL.md and update-legal-documents/SKILL.md; scripts/check.py, scripts/README.md, scripts/tests/test_check.py, and scripts/tests/test_publish_trust_center.py. The fresh-context review split the gate tests into named cases, showed the offending values in error messages, and added the user-roles read.

# APP-0029
## Title
setup-order-form: draft an order form, export it to Drive, and send it for Google eSignature, as the application standard
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-09
## Request
### Statement
Make drafting an order form and sending it for signature an application-standard skill, for a new sale, a renewal, or a change order. It settles the lines with the operator from the catalog, builds the form from a governed template, exports a PDF to the client's Drive `Order Forms/` folder, walks the user through Google Docs eSignature, and tracks the signature until `update-contracted-products` records the signed PDF. Source: maintenance's APP-0060 and APP-0101.
### Problem and Trigger
The system records a signed order form (`update-contracted-products`) but has no standard way to produce one. Forms are built by hand, prices drift from the catalog, and a sent form is tracked by memory. This affects Sales and every account owner.
### Desired Outcome
- A new skill, `setup-order-form` (roles `sales`, `customer-success-manager`), for an existing client folder (a new client runs `setup-client` first).
- It settles each line with the operator: a catalog product, quantity, frequency, start date, and unit price. Each price defaults to the Standard Price or an approved option (APP-0028). Every change is a `decision-log.md` row (Area `Contracted Products`), and a price below the floor waits for the Floor Approver.
- It builds the form from a new governed layout contract, `formats/external/order-form.md`:
  - the parties and signatory;
  - the lines with totals worked out with the operator;
  - an optional terms reference set at `setup-application`;
  - each product's Specification and Deliverables as a Services Description appendix.
  The form is a private Claude artifact and is never stored in the repository.
- On the operator's word, it exports `Order Forms/<YYYY-MM-DD>-<name>.pdf` to the client's Drive. It walks the user through placing the eSignature fields and sending the request from Google (the agent never sends). It drafts the cover email in Gmail.
- It tracks the signature as a `Client Ask` whose Due is the offer's expiry and whose Default is "the offer lapses".
- When the signed PDF returns, `update-contracted-products` stores and translates it and closes the ask.
- How to check: draft a form for a test client, change a price (see the decision row), export it (see the PDF path), and see the Client Ask. Then run `update-contracted-products` on a signed copy and see the ask closed.
### In Scope
- The skill, the external layout contract, and the price gate (with APP-0028).
- The Drive export, the eSignature walkthrough, the cover email, and the Client Ask tracking.
- `update-contracted-products` closing the ask.
- `google-docs-esignature` and `google-drive` guidance naming this route as the standard.
### Out of Scope
- The MSA or master terms themselves, and their legal review.
- Prospects without a client folder.
- Connecting to billing or accounting systems.
- Sending anything.
- Storing unsigned drafts in the repository.
### Mechanisms and Records Affected
- New `formats/external/order-form.md` and `formats/README.md`.
- New `.agents/skills/setup-order-form/SKILL.md`, `.agents/skills/README.md`, and `scripts/setup-scripts.py`.
- `.agents/skills/update-contracted-products/SKILL.md`.
- `system/external-systems.md` (`google-docs-esignature`, `google-drive`).
- `scripts/check.py` and its tests if the external format needs checks.
- `docs/build-any-ai-application.md`.
### Constraints
- The signed PDF stays the only stored form, and unsigned drafts are never stored (`formats/clients/contracted-products.md`).
- The agent never sends a form, a request, or an email.
- No payment detail appears.
- Client isolation holds.
- The overlap review found that `update-contracted-products` explicitly excludes drafting, so this is a new skill that hands off to it.
### Why Held
None. The operator made it the application standard on 2026-12-09.
### Open Points
None
## Refined Requirement
A new skill, setup-order-form (roles sales, customer-success-manager), drafts a New Order, Renewal, or Change Order for an existing client folder assigned to the user. Each line is settled from the catalog (never a retired product): quantity, frequency, dates, renewal and notice, and unit price. The price defaults to the Standard Price. Any other price, a Price Option included, is a decision row (Area Contracted Products), and a price below the Price Floor waits for the Floor Approver role's approval in so many words, recorded as a decision row. The form follows the new external layout contract formats/external/order-form.md: title and kind, form date and offer expiry; parties (the operating entity from system/organization.md, and the customer details and signatories given for the form and never stored); lines; totals worked out with the operator; renewal and notice; an optional terms sentence naming the Master Subscription Agreement's current Trust Center URL once a release exists (APP-0032 makes it required and versioned); signature blocks; and an Appendix A Services Description from each product's Specification and Deliverables. The draft is a private Claude artifact, never stored in the repository. On the operator's word it is exported as Order Forms/<YYYY-MM-DD>-<name>.pdf to the client's Drive. The user is walked through Google Docs eSignature, and a cover email is drafted in Gmail; the agent never sends either. The signature is tracked as a Client Ask with Due set to the offer expiry and Default "the offer lapses". update-contracted-products closes that ask when it records the signed PDF.
## Acceptance Criteria
- setup-order-form exists with roles sales and customer-success-manager, is listed in the skills README, and is symlinked.
- formats/external/order-form.md defines the layout and is listed in formats/README.md.
- The skill defaults to the Standard Price, writes a decision row for any other price, and refuses a below-floor price until the Floor Approver approves, with the approval recorded.
- The draft stays a private artifact. The PDF is exported only on the operator's word, the eSignature request and cover email are left to the user, and the Client Ask is opened with the offer expiry as Due and "the offer lapses" as Default.
- update-contracted-products closes that ask when it records the signed PDF.
- The google-drive, google-docs-esignature, and gmail guidance names the route.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). New formats/external/order-form.md and its formats/README.md row; system/external-systems.md guidance for google-drive, google-docs-esignature, and gmail; new .agents/skills/setup-order-form/SKILL.md with a skills README row and setup-scripts.py; update-contracted-products closes the order-form Client Ask; a check.py test that the external contract is discovered and listed; docs tree lines.
## Dependencies
- APP-0028
## Resolution
Done 2026-12-10. New skill setup-order-form (roles sales, customer-success-manager) drafts a New Order, Renewal, or Change Order for an assigned client from the catalog. Each line's price defaults to the Standard Price. Any other price, an option included, is a decision row (Area Contracted Products) written once the operator confirms the form, and a price below the floor waits for the Floor Approver's approval in so many words, recorded as its own row. The form follows the new external layout contract formats/external/order-form.md (version 1): kind, dates, and expiry; parties; lines; totals; renewal; an optional terms sentence naming the MSA's current Trust Center URL once a release exists; signatures; and an Appendix A Services Description. It stays a private Claude artifact, never stored in the repository. On the operator's word it is exported to the client's Drive as Order Forms/<YYYY-MM-DD>-<name>.pdf, the user is walked through Google Docs eSignature, and a Gmail cover email is drafted (the agent never sends). The signature is tracked as a Client Ask with Due set to the offer expiry and Default "the offer lapses", which update-contracted-products closes when it records the signed PDF. check.py's stale order-form rule now exempts external/order-form.md. Changed: formats/external/order-form.md (new), formats/README.md; system/external-systems.md (google-drive, google-docs-esignature, gmail); .agents/skills/setup-order-form/SKILL.md (new), .claude/skills/setup-order-form, .agents/skills/update-contracted-products/SKILL.md, .agents/skills/README.md; scripts/check.py, scripts/tests/test_check.py; docs/build-any-ai-application.md. The fresh-context review aligned the gate wording with the product format, handled a None or placeholder Standard Price, and closed gaps in the skill steps. Decision rows were then moved to after the operator's confirmation.

# APP-0030
## Title
Legal document set in system/legal: the standard MSA and its policies, an organization record, and update-legal-documents edit mode
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-10
## Request
### Statement
Create a default legal agreement between clients and the organization operating an application in this repository. Port every document in the 0120-contracts templates directory into `system/legal/`. The goal is a standard MSA that any B2B SaaS company running an application on this repository can lightly tweak, publish to its website, and cite by a simple URL in the order form the customer signs. It covers Subscription Software, Subscription Services, and One-Time Services.
### Problem and Trigger
No agreement governs the relationship between the operating organization and its clients. Signed order forms name no governing terms. The standard MSA and its six policies exist only outside this repository (`baseplate-kernel-modules/0120-contracts/templates`), and no record holds the operating entity's identity (legal name, entity type, formation jurisdiction, domain, notice emails), which every document needs. This affects every System Administrator, every Sales and Customer Success user who issues an order form, and every client.
### Desired Outcome
- `system/legal/` holds the eight documents ported from the templates, with the text copied as-is and each document marked `Draft`: Master Subscription Agreement, Master Subscription Agreement Guide, Security Requirements Document, Data Processing Addendum, AI Usage Policy, Refund Policy, Support Policy, and API and Usage Policy. Only each template's preamble (Template Title, Version Label, Requires Acceptance, Sort Order) becomes the system header and registry data.
- A new format governs a legal document (system header plus `status`, body the document text with its bracketed placeholders kept). `system/legal/README.md` is a registry listing each document's Slug, Title, Role (Agreement, Policy, or Guide), Publish (Yes or No; the Guide is No), Sort Order, and Status (Draft or Approved).
- A new `system/organization.md` record holds the nine placeholder values: Operating Entity Name, Operating Entity Type, Formation Jurisdiction, Public Domain, Legal Email, Support Email, Security Email, Billing Email, and Support Time Zone. `setup-application` interviews the operator for them. The documents keep the placeholders; publishing substitutes them.
- A new skill `update-legal-documents` (role `system-administrator`) in `edit` mode fills or changes `system/organization.md` and makes an operator-approved change to one or more legal documents. An edit sets the document to `Draft`; the operator's word sets it to `Approved`.
- `scripts/check.py` checks the legal documents and registry: headers, statuses, every bracketed placeholder is one of the nine, and every cross-document reference resolves to a registry slug.
- How to check: run `python3 scripts/check.py` and see it pass with eight `Draft` documents in the registry and an `organization.md` record; change a placeholder to an unknown one and see it fail.
### In Scope
- The port of all eight documents, as-is, as `Draft`.
- The legal-document and registry formats, `system/organization.md` and its format, and the `setup-application` interview for it.
- `update-legal-documents` with its `edit` mode, its row in `.agents/skills/README.md`, and `scripts/setup-scripts.py`.
- `check.py` checks and tests.
### Out of Scope
- Changing any document's wording (APP-0033).
- Publishing, WordPress, and the Trust Center (APP-0031).
- Product terms pages (APP-0034).
- Order form changes (APP-0032).
- Legal advice or counsel review.
### Mechanisms and Records Affected
- New `formats/system/` contracts for a legal document, the legal registry, and the organization record; `formats/README.md`.
- New `system/legal/` (eight documents and `README.md`) and `system/organization.md`; `system/AGENTS.md` and `system/README.md` list them.
- `AGENTS.md` In Scope.
- New `.agents/skills/update-legal-documents/SKILL.md`; `.agents/skills/README.md`; `scripts/setup-scripts.py`.
- `.agents/skills/setup-application/SKILL.md`.
- `scripts/check.py`, its tests, and `scripts/README.md`.
- `docs/build-any-ai-application.md`.
- No active documents need migrating.
### Constraints
- The overlap review found no skill covering this work; the name follows the verb list in `.agents/skills/AGENTS.md`, and publishing is a mode of this skill, not a new skill (APP-0031).
- No client fact, client name, or client term is written into `system/`. Placeholders describe only the operating entity.
- No credential, password, or token is stored.
- A legal document is never deleted.
- The skills never present the documents as legal advice. `Approved` means the operator approved it; counsel review is recommended in the Guide, not enforced.
- The source templates are read, never changed.
- Implemented with Opus.
### Why Held
Sequenced after APP-0029 (`setup-order-form`). It becomes urgent before the first order form is sent to a real client.
### Open Points
None
## Refined Requirement
Port the eight 0120-contracts templates into system/legal/ as-is, each Draft, under a new system/legal-document format whose registry is the table in system/legal/README.md (Document, Title, Role, Publish, Sort Order, Status). Status lives in the registry, not the header; the header title is the document title without placeholders; file slugs follow the templates' Trust Center URLs (security-requirements-document, data-processing-addendum). Add a single-record system/organization.md (format system/organization) holding the nine placeholder values, None until setup-application or update-legal-documents fills them. Add update-legal-documents (role system-administrator) with an edit mode covering organization details, document changes (which return a document to Draft), and approval on the operator's word. check.py validates the registry, documents, placeholders, and references; reference failures are warnings while a document is Draft and errors once it is Approved.
## Acceptance Criteria
- python3 scripts/check.py --all passes with zero errors, eight Draft documents in the registry, and system/organization.md all None; the as-is port shows only reference warnings.
- Each ported body is identical to its template after the preamble.
- An unknown placeholder is an ERROR.
- An unresolved Trust Center slug or .md link is a WARN in a Draft document and an ERROR once Approved.
- A registry row with no file, a file with no row, two Agreements, a published Guide, a duplicate Sort Order, or a bad vocabulary value is an ERROR.
- A malformed email, a domain with a scheme, or an unknown time zone in organization.md is an ERROR.
- update-legal-documents passes the skill checks, has its README row, and is linked by setup-scripts.py.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). In authority order: AGENTS.md In Scope; new formats system/organization and system/legal-document with formats/README.md rows; new system/organization.md, system/legal/README.md, and the eight documents; system/README.md and system/AGENTS.md; new update-legal-documents skill (edit mode), setup-application organization step, skills README, setup-scripts.py; check.py lint_organization and lint_legal with tests and scripts/README.md; docs/build-any-ai-application.md.
## Dependencies
None
## Resolution
Done 2026-12-10. The eight 0120-contracts templates are ported as-is (bodies byte-identical) to system/legal/, each Draft, listed in the registry system/legal/README.md; system/organization.md holds the nine placeholder fields, all None. New formats system/legal-document and system/organization; new skill update-legal-documents (role system-administrator, edit mode: organization details, document changes that return a document to Draft, approval on the operator's word); setup-application gains a Record the organization step. check.py validates the registry, documents, placeholders, and references (WARN while Draft, ERROR once Approved) and the organization record. Changed: AGENTS.md; formats/README.md, formats/system/legal-document.md (new), formats/system/organization.md (new); system/organization.md (new), system/legal/ (new: README.md and eight documents), system/README.md, system/AGENTS.md; .agents/skills/update-legal-documents/SKILL.md (new), .agents/skills/setup-application/SKILL.md, .agents/skills/README.md; scripts/check.py, scripts/tests/test_check.py, scripts/README.md; docs/build-any-ai-application.md. The fresh-context review added six regression tests and named APP-0031 as the source of publishing in the skill. The as-is port leaves two warnings: the DPA and Guide cite /trust/subprocessors, which APP-0033 resolves.

# APP-0031
## Title
Trust Center on WordPress: update-legal-documents publish mode, numbered releases at /trust/vN/, and the current set at /trust/
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-10
## Request
### Statement
Create a skill to publish the current MSA and appendix documents to a WordPress site associated with the system. Add WordPress as an external system that System Administrators configure with an endpoint for publishing legal documents. The published MSA links to the secondary documents and appendices at their published URLs. Create a Trust Center on the WordPress site that holds all the legal documents of a given version as a navigable group, with the current versions of all of them at `/trust/`.
### Problem and Trigger
The legal documents (APP-0030) have no public address, so an order form cannot cite them and a client cannot read them. Nothing records which version of the terms was public on a given date. This affects every System Administrator and every client.
### Desired Outcome
- `system/external-systems.md` gains a `# wordpress` record (Category `Other`, Status `Planned`) whose System Administration covers the site URL, a WordPress Application Password the System Administrator keeps outside the repository (an environment variable or the OS keychain), and the `/trust/` parent page, and whose Data Mapping maps legal documents and releases to WordPress pages.
- `update-legal-documents` gains a `publish` mode (role `system-administrator`). It refuses while any document with Publish `Yes` is `Draft`. It plays back exactly what will go live (the release number, each document, and each URL) and publishes only after the operator's explicit yes for that run.
- A deterministic script converts each document from Markdown to HTML, fills in the placeholders from `system/organization.md`, rewrites links between documents, and creates or updates the pages through the WordPress REST API.
- Every legal publish is release N, a full snapshot of every Publish `Yes` document at `/trust/vN/<slug>/`, with an index at `/trust/vN/`. A change to one document makes a new release that carries the unchanged documents forward. A published release is never changed.
- `/trust/` always links the current version of every legal, policy, and product terms document, and `/trust/<slug>/` shows the current version of each legal document. `/trust/releases/` lists every release with a link to its index. Every Trust Center page carries the same menu of the documents in its set and a link back to its index. The `/trust/` index lists each document's title, release number, and effective date.
- Links in the MSA text to its policies point to the current URLs (`/trust/<slug>/`).
- New terms take effect on release.
- `system/legal/publications.md` records each release: Release, Published date, Index URL, and Commit. Its `# Product Pages` section stays `None` until APP-0034.
- How to check: publish to a test WordPress site; see `/trust/v1/` and `/trust/`; change one policy, publish, and see `/trust/v2/` with all documents, `/trust/v1/` unchanged, `/trust/` pointing to v2, and two rows in the log.
### In Scope
- The `# wordpress` external system record.
- The `publish` mode, the publish script, and the release log and its format.
- The release URL scheme, the `/trust/` and `/trust/releases/` indexes, and the Trust Center menu.
- `check.py` checks and tests.
### Out of Scope
- Product terms pages (APP-0034).
- The wording of the documents, including §2.2 (APP-0033).
- Notifying clients of a new release.
- WordPress theme or design work beyond the Trust Center menu.
- Hosting WordPress itself.
### Mechanisms and Records Affected
- `system/external-systems.md` (`# wordpress`).
- `.agents/skills/update-legal-documents/SKILL.md` (`publish` mode); `.agents/skills/README.md`.
- A new publish script under `scripts/`, plus `scripts/README.md` and tests.
- New format for `system/legal/publications.md`; `formats/README.md`; `system/AGENTS.md`.
- `scripts/check.py`.
- `docs/build-any-ai-application.md`.
### Constraints
- The agent never types, stores, or logs the WordPress Application Password; no credential appears in the repository.
- Publishing is public: one explicit yes from the operator per run, after the playback.
- A published release is never edited or deleted.
- Only `Approved` documents are published.
- Implemented with Opus.
### Why Held
Waits on APP-0030. It becomes urgent before the first order form is sent to a real client.
### Open Points
None
## Refined Requirement
update-legal-documents gains a publish mode that publishes every Publish yes document as Trust Center release N on the organization's WordPress site through a new standard-library script, scripts/publish-trust-center.py. Release N is a full, never-edited snapshot at /trust/vN/<slug>/ with an index at /trust/vN/; /trust/<slug>/ and the /trust/ index always show the current release; /trust/releases/ lists every release; every page carries the Trust Center menu of its set and a link to its index. Placeholders are filled from system/organization.md, and Trust Center references and relative .md links point to the current URLs. The effective date shown is the publish date. The script refuses while a Publish yes document is Draft, while a placeholder value it needs is None, or when release N already exists. A --dry-run renders the release locally with no network for the playback and tests; the live run needs the operator's explicit yes and reads the site and credentials only from WORDPRESS_SITE, WORDPRESS_USER, and WORDPRESS_APP_PASSWORD. The release log is system/legal/publications.md (new format system/legal-publications: # Releases and # Product Pages). system/external-systems.md gains a # wordpress record (Category Other, Status Planned).
## Acceptance Criteria
- A dry run against the ported set, with organization values filled and every document Approved, writes /trust/, /trust/releases/, /trust/v1/, /trust/v1/<slug>/, and /trust/<slug>/ pages with placeholders filled, links to current URLs, and the menu on every page; the Guide is not published.
- The script refuses with a Draft published document, a None placeholder value it needs, or an existing release.
- Against a fake WordPress server, release 1 creates every page; a second publish creates release 2, leaves release 1's pages untouched, and updates the current pages; publications.md gains a row per release.
- No credential is read from anywhere but the environment, and none is printed.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). New format system/legal-publications and system/legal/publications.md; system/legal-document to version 2 naming publications.md and the URL scheme, with the eight documents migrated; system/external-systems.md # wordpress record; system/AGENTS.md and system/legal/README.md; update-legal-documents publish mode and its README row; new scripts/publish-trust-center.py with a built-in Markdown converter, dry run, and WordPress REST client; check.py lints publications.md and skips it in the legal registry; scripts/README.md, tests (converter, refusals, dry run, fake WordPress server), and docs/build-any-ai-application.md.
## Dependencies
- APP-0030
## Resolution
Done 2026-12-10. update-legal-documents gains a publish mode: a dry run builds every page locally, the operator gets a playback and gives an explicit yes, and the live run publishes through the new standard-library scripts/publish-trust-center.py. That script builds Trust Center release N at /trust/vN/<slug>/ with an index at /trust/vN/, updates /trust/, /trust/<slug>/, and /trust/releases/, puts the Trust Center menu on every page, fills placeholders from system/organization.md, and points references and links at the current URLs. It refuses a Draft published document, a needed None organization value, uncommitted legal changes, a non-https site, or an existing release; it reads credentials only from the environment and never prints them; and it appends the release row to the new system/legal/publications.md (format system/legal-publications). system/legal-document moves to version 2, and the eight documents are migrated. system/external-systems.md gains a # wordpress record (Category Other, Planned). Changed: formats/README.md, formats/system/legal-document.md, formats/system/legal-publications.md (new); system/legal/ (README.md, publications.md (new), eight document headers), system/external-systems.md, system/AGENTS.md; .agents/skills/update-legal-documents/SKILL.md, .agents/skills/setup-application/SKILL.md, .agents/skills/README.md; scripts/publish-trust-center.py (new), scripts/check.py, scripts/README.md, scripts/tests/test_check.py, scripts/tests/test_publish_trust_center.py (new, with a local fake WordPress server); docs/build-any-ai-application.md. The fresh-context review kept #anchors on rewritten links, required https except on localhost, reported network errors cleanly, listed the pages written on a partial failure, and added tests and skill entry checks. No live WordPress site was contacted.

# APP-0032
## Title
Order forms governed by the published MSA: the agreement URL and acceptance clause, the Agreement Version override, product terms links, Contract Category, and the Agreement column
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-10
## Request
### Statement
Integrate our current concept of order forms with the legal agreement in `system/legal/`. Each order form names the Master Subscription Agreement as the governing legal agreement, and accepting an order form constitutes acceptance of the MSA. The order forms we create reference the published URL for the MSA. Any product or service listed on an order form falls under the MSA.
### Problem and Trigger
An order form here names no governing terms, so a signed form commits the client to prices and quantities without the legal terms that govern them. APP-0029's order form has only an optional terms reference and leaves the MSA out of scope. Nothing records which version of the terms a client signed under. This affects Sales, every account owner, and every client.
### Desired Outcome
- `formats/external/order-form.md` (from APP-0029) requires the MSA's title, release number, and URL, and the clause: "By signing this Order Form, Customer accepts the Master Subscription Agreement at <URL>, which governs this Order Form."
- By default the form links the current URL (`/trust/master-subscription-agreement/`), and the current published MSA and appendices govern. With the Agreement Version override, the form links the release URL (`/trust/vN/master-subscription-agreement/`), and release N's MSA and appendices govern that form's services while its lines are in force, including automatic renewals. A later order form decides again.
- The form's overrides section is limited to the Permitted Overrides in MSA §3.4, Agreement Version included.
- Each line links its product's terms page at `/trust/products/<slug>/`. That page is never pinned.
- `formats/system/product.md` gains `## Contract Category` (Subscription Software, Subscription Services, or One-Time Services); `update-product` asks for it; the form groups its lines by category.
- `formats/clients/contracted-products.md` adds an `Agreement` column to `# Contracted Products` and `# Ended Products`: `Release N`, the release the line's Source form was signed under, followed by ` Pinned` when that form carries the Agreement Version override; `None` for forms signed before this change. `update-contracted-products` takes the value from the PDF and opens a `Gap` client issue when a form signed after this change names no agreement.
- `setup-order-form` refuses to draft while no release is published.
- How to check: draft a form for a test client with and without the override and see the current and release URLs, the clause, and the product links; record a signed copy and see `Release N` and `Release N Pinned` in the Agreement column; record a signed form with no agreement and see the Gap.
### In Scope
- The order form contract, `setup-order-form`, and the Agreement Version override.
- `## Contract Category` in the product format and `update-product`.
- The `Agreement` column, `update-contracted-products`, and the migration of existing `contracted-products.md` files (the practice client) to `None`.
- `check.py` checks and tests.
### Out of Scope
- The MSA wording, including §2.2 and §3.4 (APP-0033).
- Publishing (APP-0031) and product terms pages (APP-0034).
- Changing order forms already signed.
- Sending anything.
### Mechanisms and Records Affected
- `formats/external/order-form.md` and `.agents/skills/setup-order-form/SKILL.md` (from APP-0029).
- `formats/system/product.md` and `.agents/skills/update-product/SKILL.md`.
- `formats/clients/contracted-products.md` (a format version change) and `.agents/skills/update-contracted-products/SKILL.md`.
- `clients/practice-established-client/contracted-products.md` (migration).
- `scripts/check.py`, its tests, and `scripts/README.md`.
- `docs/build-any-ai-application.md`.
### Constraints
- The signed PDF stays the only stored form; unsigned drafts are never stored.
- Forms signed before this change are not flagged.
- The agent never sends a form, a request, or an email.
- Client isolation holds.
- Implemented with Opus.
### Why Held
Waits on APP-0029, APP-0031, and APP-0034. It becomes urgent before the first order form is sent to a real client.
### Open Points
None
## Refined Requirement
formats/external/order-form.md version 2: a required Governing Agreement part names the Master Subscription Agreement's title, release number, and URL, with the clause "By signing this Order Form, Customer accepts the Master Subscription Agreement at <URL>, which governs this Order Form." By default the URL is the current https://<Public Domain>/trust/master-subscription-agreement/ and the current MSA and appendices govern. Under the Agreement Version override the URL is the release URL /trust/vN/master-subscription-agreement/, and release N governs that form's services while its lines are in force, renewals included. An Overrides part lists only Permitted Overrides of MSA §3.4 plus Agreement Version. Each line links its product's /trust/products/<slug>/ page, which is never pinned, and lines are grouped by Contract Category. formats/system/product.md version 3 adds ## Contract Category after ## Pricing Model (Subscription Software, Subscription Services, One-Time Services), and update-product asks for it. formats/clients/contracted-products.md version 2 adds an Agreement column (Release N, Release N Pinned, or None) to both tables; check.py checks the shape and that release N is in system/legal/publications.md. update-contracted-products takes the value from the PDF and opens a Gap when a form signed on or after the first release's date names no agreement. The practice client migrates with None. setup-order-form refuses to draft while no release is recorded. The MSA wording is APP-0033's.
## Acceptance Criteria
- The order form contract requires the MSA title, release, URL, and clause; defaults to the current URL; uses the release URL under the Agreement Version override; limits overrides to MSA §3.4 plus Agreement Version; links each product's terms page; and groups lines by Contract Category.
- A product without a valid Contract Category fails check.py.
- contracted-products.md accepts Release N, Release N Pinned, and None in Agreement, and rejects other values and releases not in the log. The practice file is migrated.
- update-contracted-products records the Agreement and opens a Gap for a post-change form that names none.
- setup-order-form refuses with no release.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). formats/external/order-form.md version 2; formats/system/product.md version 3 (Contract Category); formats/clients/contracted-products.md version 2 (Agreement column) with the practice client migrated and any practice seed updated; setup-order-form, update-product, update-contracted-products, and skills README rows; check.py checks, tests, and scripts/README.md; docs.
## Dependencies
- APP-0029
- APP-0031
- APP-0034
## Resolution
Done 2026-12-10. Order forms now name the Master Subscription Agreement as their governing agreement. formats/external/order-form.md version 2:
- adds a required Governing Agreement part (title, release, URL, and the exact acceptance clause), defaulting to the current /trust/master-subscription-agreement/ URL, with the Agreement Version override pinning /trust/vN/master-subscription-agreement/;
- adds an Overrides part limited to the sections MSA §3.4 lists plus Agreement Version;
- links each product line to its /trust/products/<slug>/ page, which is never pinned;
- groups lines by Contract Category.
formats/system/product.md version 3 adds ## Contract Category (Subscription Software, Subscription Services, One-Time Services). formats/clients/contracted-products.md version 2 adds an Agreement column (Release N, Release N Pinned, or None), checked against system/legal/publications.md; the practice client was migrated. setup-order-form refuses without a release or a product terms page, settles the agreement and overrides, and records the override as a decision row. update-contracted-products takes the Agreement from the PDF and opens a Gap when a form signed on or after the first release's date names no agreement or an unclear one. update-product asks for the category.
Changed: formats/external/order-form.md, formats/system/product.md, formats/clients/contracted-products.md; clients/practice-established-client/contracted-products.md; .agents/skills/setup-order-form, update-product, and update-contracted-products SKILL.md files and .agents/skills/README.md; scripts/check.py (including a publications.md change re-linting every client), scripts/README.md, scripts/tests/test_check.py, scripts/tests/test_publish_trust_center.py; docs/build-any-ai-application.md.
For APP-0033, the fresh-context review found that the MSA's current wording conflicts with these mechanics:
- §2.5 has each form name the version it amends, with a new version governing from the next Renewal Term;
- §3.2 has a form amend the version it names;
- §3.4 does not list Agreement Version;
- §2.4 and Exhibit A.1 and A.6 assume a link to a specific version.

# APP-0033
## Title
Corpus review of the MSA and its policies: one review of all legal documents together, on Fable, to a generic B2B SaaS standard
## Kind
Docs
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-10
## Request
### Statement
Run a review and update of the MSA and related appendices to make sure they align with the system we have and our requirements. Review the legal documents and setup as a single corpus rather than one at a time. Run the review with Fable as the model. The MSA and its appendices cover every product and service the operating company sells. As part of this update, change §2.2 so that we can update the MSA and its appendices unilaterally by publishing a new version to the website. That is the default, and an order form can override it: if it does, the specific version linked in the order form governs; if not, the current version at the Trust Center URL governs.
### Problem and Trigger
The ported documents (APP-0030) were written for the Baseplate product. They assume Trust Center generation and in-product acceptance, Online Orders and the Subscriptions module, Customer Administrators signing inside the product, an Order Forms module, AI Credits, and Vercel hosting. None of that exists here. §2.2 limits policy changes during a term and does not let the provider update the MSA itself. Published as they stand, the documents would misdescribe how clients contract and are served. This affects every client and every operator who adopts the standard.
### Desired Outcome
- All eight documents are reviewed together as one corpus, and the Baseplate assumptions are removed or replaced.
- A signed order form is the only way to accept the MSA.
- The scope is every product and service the operating company sells, and each of Subscription Software, Subscription Services, and One-Time Services is fully covered.
- §2.2 lets the provider update the MSA and its appendices by publishing a new release. New terms take effect on release. By default the current version at the Trust Center URL governs; with the Agreement Version override, a new Permitted Override in §3.4, the linked release's MSA and appendices govern that form's services while its lines are in force.
- The Specification terms (§1.24 and §3.5) include each product's terms page at `/trust/products/<slug>/`, and the provider may update product terms at any time, even under the Agreement Version override.
- Each default in the Guide's defaults table is walked with the operator and kept or changed.
- Every cross-reference resolves.
- The review decides which deployment-specific facts (such as the hosting provider and subprocessors) become `system/organization.md` fields and which stay fixed text, and whether a subprocessor list becomes its own Trust Center document (the DPA cites `/trust/subprocessors`).
- The Guide is rewritten to match.
- Every document ends `Approved`, ready for release 1.
- How to check: search the corpus for Online Order, Trust Center generation, Customer Administrator, module, Credit, and Vercel and find none left unintended; read §2.2, §3.4, and the Specification terms; see `python3 scripts/check.py` pass with every document `Approved`.
### In Scope
- The wording of all eight documents in `system/legal/`.
- Any `system/organization.md` fields and placeholders the review adds, with their format and checks.
- A subprocessor document, if the review decides on one.
### Out of Scope
- Company-specific tailoring; that is `update-legal-documents` edit mode after release 1.
- Legal advice and counsel review.
- Publishing (APP-0031), product pages (APP-0034), and order form mechanics (APP-0032).
- Notifying clients of a new release.
### Mechanisms and Records Affected
- `system/legal/` (all eight documents and `README.md`).
- `system/organization.md`, its format, `update-legal-documents`, and `setup-application`, if fields are added.
- `scripts/check.py` and its tests, if the placeholder vocabulary changes.
### Constraints
- The review runs on Fable (`claude-fable-5-2`); the other items in this set run on Opus.
- The result is a generic standard for any B2B SaaS operator using this repository, not one organization's terms.
- One review of all eight documents together.
- The skills never present the documents as legal advice.
- No client fact is written into `system/`.
### Why Held
Waits on APP-0030. It becomes urgent before the first order form is sent to a real client.
### Open Points
None
## Refined Requirement
One corpus review of the legal set on Fable, then a rewrite to what this application does. A signed Order Form is the only acceptance (MSA 2.4), binding when both parties have signed. MSA 2.2 lets the provider update the agreement and the policies by publishing a new Release, in force on release, with one floor: no update to the agreement, a policy, or Product Terms materially reduces the security, data protection, support, or availability commitments, or adds a material cost or restriction, during a Subscription Term in force. There is no notice obligation; the Trust Center release list is the notice. MSA 2.5 and a new entry in 3.4 carry the Agreement Version override. MSA 3.3 becomes Product Terms, never fixed by that override, and the Specification (1.24, 3.5) includes them. A product's features and capabilities are defined only in its Product Terms; the agreement and the policies make no product capability claim. Online Orders, in-product acceptance, Customer Administrators and Representatives, modules, AI Credits, and Vercel are removed; notices go to the Customer Contacts on the Order Form. The API and Usage Policy becomes a general API, usage-limit, and fair-use policy with no overage unless the Order Form states a rate. Hosting is generic wording pointing at a new ninth document, Subprocessors, published at /trust/subprocessors, never fixed by the override, shipped with None and left Draft until the operator lists real subprocessors. Defaults: renewal and the unstated initial term are twelve months unless the Order Form says otherwise; recurring lines are invoiced in advance at their frequency, no more often than monthly, and one-time lines on completion; every other default in the Guide's table is kept. Section numbers that skills and formats cite do not move. The Guide is rewritten to match.
## Acceptance Criteria
- No unintended Online Order, Trust Center generation, Customer Administrator, module, Credit, or Vercel remains in the corpus, and no product capability claim remains in the agreement or a policy.
- MSA 1.24, 2.2, 2.4, 2.5, 3.3, 3.4, and 3.5 read as decided, and Exhibit A matches the order-form contract.
- Every cross-reference resolves, and check.py --all reports no warning on the legal set.
- The Guide matches the set and holds the decided defaults table.
- Every document the operator approves by word is Approved; Subprocessors stays Draft by decision.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 on the operator's answers to ten decisions. Rewrite the Master Subscription Agreement (sections 1 to 3, targeted edits in 4 to 18, Exhibit A), the API and Usage Policy, the Security Requirements Document, and the Guide; make targeted edits to the Data Processing Addendum, AI Usage Policy, Refund Policy, and Support Policy; add subprocessors.md and its registry row; update the test that expected the subprocessors warning. No format, script, or organization-record change.
## Dependencies
- APP-0030
## Resolution
Done 2026-12-10. The legal set was reviewed as one corpus on Fable and rewritten to the operator's ten decisions.
- Master Subscription Agreement: sections 1 to 3 and Exhibit A are new, with targeted edits in 4 to 18. A signed Order Form is the only acceptance and binds when both parties have signed. Section 2.2 lets the provider update the agreement and policies by publishing a Release, in force on release, with no notice beyond the release list and one floor on mid-term reductions. Sections 2.5 and 3.4 carry the Agreement Version override. Section 3.3 is Product Terms, which alone define a product's capabilities and are never fixed by the override. Definitions 1.13 to 1.21 were renumbered; every number that skills and formats cite stayed.
- API and Usage Policy and Security Requirements Document: rewritten without AI Credits, Vercel, the product role model, or any product capability claim.
- Data Processing Addendum, AI Usage Policy, Refund Policy, Support Policy: targeted edits for Customer Contacts, Releases, credits, and capability claims. Subprocessor changes are notified by publishing the list.
- subprocessors.md: new ninth document (Role Policy, Publish yes), listed as a Policy in MSA 1.16, shipped with None and left Draft; release 1 is blocked until the operator lists real subprocessors and approves it.
- Guide: rewritten, with the defaults table as kept and a list of facts to confirm and points for counsel.
Calls made beyond the ten answers, reported to the operator before approval: a change order is a new Order Form (6.4); the force majeure exit covers Subscription Services (18.4, Refund 2); use beyond a limit may be declined at once (4.5). Left as they were: the 60-day feature discontinuation notice (4.6) and the DPA's standing security floor (7.1, Annex II).
The operator approved eight documents by word on 2026-12-10; they are Approved in system/legal/README.md. Changed: every file in system/legal/ except publications.md; scripts/tests/test_check.py (the legal tests now set their own statuses, and the set checks with no reference warnings). check.py now warns on each None field of system/organization.md, because approved documents need those values before publishing. No format, script, or organization-record change. The fresh-context review ran a 45-item plan and fixed references, Exhibit A wording, and stale terms.

# APP-0034
## Title
Product terms pages in the Trust Center: every catalog product at /trust/products/<slug>/, maintained and published by the System Administrator
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-10
## Request
### Statement
Pushing the updated Trust Center documents also publishes a terms page for every product in the product catalog, with the product's description, customer obligations, and other relevant fields. These product terms and conditions pages are part of the Trust Center and are maintained and published by the System Administrator. They live at discrete URLs under `/trust/products/<slug>/` and are not part of the versioned document set; we always keep the right to update and modify them at any time, unlike the MSA and appendices, whose automatic updates an order form can override.
### Problem and Trigger
A product's terms (what the client receives, must do, and cannot expect) live only in `system/products/`, so a client cannot read them and an order form cannot link to them. `update-product` can be run by Sales as well as the System Administrator, although these fields are about to become public contract terms. This affects every client and every System Administrator.
### Desired Outcome
- Each publish run of `update-legal-documents` also publishes every product in `system/products/` at `/trust/products/<slug>/`, showing Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions, and nothing else.
- Product pages are not versioned and not part of any release. A run that changes only products updates their pages without making a new release.
- The playback lists every product added, changed, or retired since the last publish, and nothing goes live without the operator's explicit yes.
- A retired product's page stays at its URL, marked "No longer sold; governs existing orders", and is listed under "Retired Products".
- The `/trust/` index and the Trust Center menu list the products under "Product Terms".
- `system/legal/publications.md` `# Product Pages` records each product's URL and last published date.
- Only the System Administrator can run `update-product`.
- How to check: add a test product, publish, and see its page with exactly the six fields; change it and publish, and see the page updated with no new release; retire it and see it marked and listed under "Retired Products".
### In Scope
- Product page publishing in the `publish` mode and its script.
- The `# Product Pages` log, the index and menu entries, and the retired-product page.
- `update-product` roles.
### Out of Scope
- Prices, Pricing Model and Unit, Specification, Contract Category, Onboarding, and Internal Notes on the page.
- Versioning product pages.
- Order form links to product pages (APP-0032).
- The MSA wording that makes product terms updatable at any time (APP-0033).
### Mechanisms and Records Affected
- `.agents/skills/update-legal-documents/SKILL.md` (`publish` mode) and the publish script.
- `system/legal/publications.md` and its format.
- `.agents/skills/update-product/SKILL.md` (roles) and `.agents/skills/README.md`.
- `system/external-systems.md` (`# wordpress` Data Mapping).
- `scripts/check.py`, its tests, and `scripts/README.md`.
- `docs/build-any-ai-application.md`.
### Constraints
- A product page never shows a price or a client fact.
- Retired products stay published; a product file is never deleted.
- Publishing is public: one explicit yes from the operator per run.
- Implemented with Opus.
### Why Held
Waits on APP-0031. It becomes urgent before the first order form is sent to a real client.
### Open Points
None
## Refined Requirement
Each publish run also publishes every product in system/products/ at /trust/products/<slug>/ showing exactly Name (as the title), Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions, and every retired product in archive/products/ at the same kind of URL marked "No longer sold; governs existing orders." Product pages sit under a products page beneath trust, are not versioned, and belong to no release. A run creates release N+1 only when a published legal document, the legal registry, or system/organization.md changed since the last release's commit (the first run always makes release 1); a run that changes only products updates product pages without a new release. The /trust/ index and every menu list current products under "Product Terms" and retired ones under "Retired Products". system/legal/publications.md # Product Pages becomes a current-state table (Product, URL, Published, Commit): a row is added on first publish and its Published and Commit change only when the page content changes. The dry-run playback lists products added, changed, and retired. update-product becomes System Administrator only, and update-contracted-products hands a missing product to a System Administrator.
## Acceptance Criteria
- A test product publishes with exactly the six fields and no price, pricing model, specification, onboarding, or internal notes.
- Changing only that product and publishing updates its page and its # Product Pages row, with no new release row and no new /trust/vN/ page.
- A retired product's page stays at its URL, marked "No longer sold; governs existing orders", and is listed under "Retired Products".
- /trust/ and the menus list "Product Terms".
- Only system-administrator can run update-product.
- check.py --all, setup-scripts.py --check, and run-tests.py --full exit 0.
## Plan
Finalized 2026-12-10 (operator accepted all plans as proposed). system/legal-publications to version 2 (# Product Pages gains Commit and becomes current-state) with publications.md migrated; # wordpress Data Mapping and guidance; system/AGENTS.md; update-legal-documents publish mode, update-product roles and publication note, update-contracted-products hand-off, formats/system/product.md public-fields note, skills README rows; publish-trust-center.py product pages, retired marking, index and menu sections, release-needed decision, product-only runs, Product Pages upsert, product playback; check.py, scripts/README.md, tests; docs.
## Dependencies
- APP-0031
## Resolution
Done 2026-12-10. Each update-legal-documents publish run now also publishes every catalog product at /trust/products/<slug>/ (Name, Description, Deliverables, Client Responsibilities, Service Limits, Exclusions only), keeps a retired product's page up marked "No longer sold; governs existing orders.", and lists products under "Product Terms" and "Retired Products" on /trust/, /trust/products/, and every current page's menu (a release page links the product index instead, since it never changes). A run makes a new release only when a published legal document, the registry's Publish yes rows, or system/organization.md changed since the last release; a product-only run makes none. system/legal/publications.md # Product Pages is current state, one row per product matched by slug, refreshed only when its published content changes. update-product is System Administrator only, and update-contracted-products hands a missing product to that role. Changed: formats/system/legal-publications.md (version 2), formats/system/legal-document.md (version 3; the eight documents migrated), formats/system/product.md; system/legal/publications.md, system/legal/*.md headers, system/external-systems.md, system/README.md, system/AGENTS.md; .agents/skills/update-legal-documents/SKILL.md, update-product/SKILL.md, update-contracted-products/SKILL.md, .agents/skills/README.md; scripts/publish-trust-center.py, scripts/check.py, scripts/README.md, scripts/tests/test_check.py, scripts/tests/test_publish_trust_center.py; docs/build-any-ai-application.md. The fresh-context review judged a product change on its published content only (a price edit is not a change), ignored the Guide's status in the release decision, refused reserved slugs, and added tests.

# APP-0035
## Title
Escaped pipes in Markdown table cells, honoured by check.py and the Trust Center publisher

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
A Markdown table cell in a governed file cannot hold a literal pipe character today. `scripts/check.py` splits every table row on each `|`, and `formats/README.md` says nothing about pipes in cells, so a cell that needs a pipe, such as the exact title of a document that contains one, cannot be written. Allow an escaped pipe (`\|`) inside a table cell: `formats/README.md` states the rule beside its table conventions, and `check.py` treats `\|` as part of the cell rather than a column break, with a test. No format gains a section, column, or vocabulary value, so no format version bump and no migration.

Source: arcbound's APP-0018

### Problem and Trigger
Not yet seen in this repository; it is a gap another application on the framework hit when citing a document title that contains a pipe. Today a table cell cannot carry a literal `|`, because `scripts/check.py` (`parse_table` and `decision_numbers`) and `scripts/publish-trust-center.py` split every table row on each pipe. It affects anyone recording an exact title or string that contains one.

### Desired Outcome
- `formats/README.md` allows `\|` in a table cell beside its table conventions.
- `scripts/check.py` reads a row holding `\|` as one cell with the right column count, and the escaped pipe stays part of the cell's value.
- `scripts/publish-trust-center.py` splits table rows the same way and shows a plain `|` in the published HTML.
- Tests in `scripts/tests/test_check.py` and `scripts/tests/test_publish_trust_center.py` prove each.

### In Scope
- The escaped-pipe rule in `formats/README.md`.
- One shared table-row splitter in `scripts/check.py`, used by every place that splits a row today.
- The same splitting, and rendering `\|` as `|`, in `scripts/publish-trust-center.py`.
- Tests for both scripts.

### Out of Scope
- The APP-0028 rule that product Price Options labels are pipe-free, which stays as it is.
- Any other escape sequence, such as an escaped backslash before a pipe.
- Migrating any document; none carries a pipe in a cell today.
- Any other change to table syntax.

### Mechanisms and Records Affected
- `formats/README.md` (rule text only).
- `scripts/check.py` and `scripts/tests/test_check.py`.
- `scripts/publish-trust-center.py` and `scripts/tests/test_publish_trust_center.py`.
- No format changes shape: no `format_version` bump and no active document migrates.

### Constraints
- An unescaped pipe still separates columns.
- Column counts are still enforced.
- Every file that passes `python3 scripts/check.py` today still passes unchanged.

### Why Held
No file in this repository needs a pipe in a table cell yet. It becomes urgent the first time a cell must cite an exact title or string that contains one.

### Open Points
None

## Refined Requirement
A table cell in a governed file may carry a literal pipe written as `\|`. Every script that splits a Markdown table row splits on an unescaped `|` only and turns each `\|` into a plain `|` in the cell's value. An unescaped pipe still separates columns, column counts are still enforced, every file that passes today still passes, and APP-0028's pipe-free Price Options labels stay pipe-free: an escaped pipe in a label is still refused, since its value holds `|`.

## Acceptance Criteria
1. `formats/README.md` states the escaped-pipe rule beside its table conventions.
2. `scripts/check.py` and `scripts/publish-trust-center.py` split table rows only on unescaped pipes through one shared helper and unescape `\|`; no split on every pipe remains in `scripts/`.
3. Tests show a row with `\|` parses to the right column count with `|` in the value, an unescaped extra pipe is still a malformed row, a Price Options label with `\|` is still refused, and the Trust Center renders `\|` as one cell holding `|`.
4. `python3 scripts/check.py --all`, `python3 scripts/setup-scripts.py --check`, and `python3 scripts/run-tests.py --full` pass.

## Plan
`formats/README.md` gains the rule. `scripts/check.py` gains `split_table_row`, used by `parse_table` and `decision_numbers`; `scripts/publish-trust-center.py` imports it for `table_rows` and its HTML table renderer. Tests in scripts/tests/test_check.py and scripts/tests/test_publish_trust_center.py. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0035.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `formats/README.md` allows a literal pipe in a table cell as `\|`. `scripts/check.py` gains `split_table_row`, which splits on unescaped pipes and unescapes `\|`, used by `parse_table` and `decision_numbers`, and now refuses a pipe in a Price Options label explicitly, since the parser no longer does. `scripts/publish-trust-center.py` uses the same helper for its tables and HTML rendering. Tests in scripts/tests/test_check.py and scripts/tests/test_publish_trust_center.py. The fresh-context review added a test that `table_rows` returns a plain `|` in a cell's value.

# APP-0036
## Title
A new product purchase opens the onboarding runs its catalog entry names

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
Every purchase of a catalog product a client does not already hold, by a new or an existing client, opens the onboarding runs that product's `## Onboarding` field names, so a newly bought product is never set up ad hoc. The field already exists on each product in `formats/system/product.md`, but no skill acts on it.

Source: arcbound's APP-0049

### Problem and Trigger
A product's `## Onboarding` field names the processes or stages its purchase should start, but no skill reads it: `update-product` writes it and `setup-order-form` keeps it off the form, and nothing opens the runs. Setting up a newly bought product, for a new client or for an existing client adding one, is left to memory. Not yet seen in this repository, which records no products; it affects the account owner and the roles that own those processes.

### Desired Outcome
- After it records a signed order form, `update-contracted-products` opens, for each line whose catalog product is not already in force for the client, one `# In Flight` run in `clients/<slug>/process-runs.md` per `## Onboarding` entry of that product.
- An entry naming a process opens its run at Stage 1; an entry naming `<Process Name>: Stage N: <Stage Name>` opens the run at that stage.
- Each run's Status Notes name the product and the order form, such as `Onboarding <product name>, order form <file name>`.
- When a run of the same process is already in flight for the client, no second run opens; the skill reports it and the operator decides.
- The runs to open appear in the skill's before-and-after playback and open only after the operator confirms.
- Checked by recording an order form that adds a product with an Onboarding entry for an existing client and finding the run, and by recording a renewal of a product in force and finding none.

### In Scope
- A step in `update-contracted-products` that opens the runs after the contracted products are written, shown in its playback.
- What counts as a new purchase: a form line whose catalog product is not already in force for the client.
- Opening a run at a named stage, and the rule change in `formats/clients/process-runs.md` that allows it.
- Naming the product and order form in each run's Status Notes.
- Skipping and reporting a run whose process is already in flight for the client.

### Out of Scope
- What any onboarding process contains; this repository ships none.
- Products whose `## Onboarding` is `None`, and lines whose product is `None`.
- Renewals and changes of price, quantity, or term for a product already in force.
- Closing or changing runs when a product line ends.
- Any change to `setup-client` or `setup-order-form`.
- A separate trigger for products sold to begin later.

### Mechanisms and Records Affected
- `.agents/skills/update-contracted-products/SKILL.md` and its row in `.agents/skills/README.md`.
- `formats/clients/process-runs.md`: the rule that a run enters at Stage 1 also allows the stage a product's Onboarding names, with a `format_version` bump, `scripts/check.py` following, and the practice clients' `process-runs.md` files migrated to the new version.
- `formats/system/product.md`: one sentence that `update-contracted-products` acts on `## Onboarding`.

### Constraints
- Client isolation holds: a run is opened only in the client's own folder.
- Process run rows are never deleted.
- `## Onboarding` never appears on an order form.
- Opening a run needs no decision row.

### Why Held
No products or onboarding processes are recorded in this repository yet. It becomes urgent when the first product with an `## Onboarding` entry is sold.

### Open Points
None

## Refined Requirement
When `update-contracted-products` records a signed order form, after it writes `contracted-products.md` it opens the onboarding runs of each new purchase in the client's own `process-runs.md`. A new purchase is a line this form adds whose Product is a catalog product not in `# Contracted Products` before the form; a renewal or a change of price, quantity, or term of a product in force is not one, even when the form ends the old line and adds a replacing one, while a product that has only ended is a new purchase again, and several lines of one product count once. For each new purchase whose `## Onboarding` is not `None`, one `# In Flight` row opens per bullet: a process opens at `Stage 1`, and `<Process Name>: Stage N: <Stage Name>` opens at that stage, with the next unused `#`, `Opened` and `Updated` today, `Responsible` the entry stage's owning role or `Automation`, and Status Notes `Onboarding <product name>, order form <file name>`. When a run of the same process is already in flight (or two entries on the form name one process), no second run opens: the skill reports it and the operator decides whether to add the product and form to that run's Status Notes or leave it. An entry that no longer resolves to a process or stage opens nothing and goes to a System Administrator for `update-product`. The runs to open and those skipped are shown in the before-and-after playback and written only after the operator confirms; no decision row is written. Runs open when the form is recorded whatever the line's Starts date, and the same step runs when `setup-client` hands over a PDF, since `setup-client` creates `process-runs.md` first. `formats/clients/process-runs.md` goes to version 3, allowing entry at the stage a product's Onboarding names, and the practice clients' `process-runs.md` migrate; `scripts/check.py` reads the version from the contract and has no Stage 1 check, so its code is unchanged. `formats/system/product.md` gains one sentence on the Onboarding field saying `update-contracted-products` acts on it; it adds no section, column, vocabulary, or rule, so that format keeps version 3.

## Acceptance Criteria
1. `update-contracted-products` `record` mode, after writing `contracted-products.md`, opens one `# In Flight` run per `## Onboarding` entry of each line whose catalog product was not in `# Contracted Products` before the form, in the client's own `process-runs.md` only.
2. A process entry opens at `Stage 1`, and a `<Process Name>: Stage N: <Stage Name>` entry opens at that stage, with `Responsible` the stage's owning role or `Automation`.
3. Each opened run's Status Notes read `Onboarding <product name>, order form <file name>`.
4. When a run of the same process is already in flight for the client, no second run opens; the skill reports it and the operator decides.
5. The runs to open and those skipped appear in the skill's playback, open only after the operator confirms, and write no decision row.
6. Renewals and changes to a product in force, lines with Product `None`, and products whose Onboarding is `None` open nothing.
7. `formats/clients/process-runs.md` is version 3 and allows entry at the named stage, both practice clients' `process-runs.md` are migrated, and `formats/system/product.md` says `update-contracted-products` acts on `## Onboarding`.
8. Walking the skill through a form that adds a product with an Onboarding entry for an existing client yields the run, and through a renewal of a product in force yields none.
9. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
No root `AGENTS.md` or process change. `formats/clients/process-runs.md` goes to version 3 with the entry-stage rule and `Opened` wording; `formats/system/product.md` gains one sentence on Onboarding (no version change). Both practice clients' process runs files move to version 3. `clients/AGENTS.md` notes that `update-contracted-products` opens a new purchase's onboarding runs. `.agents/skills/update-contracted-products/SKILL.md` adds the new-purchase reading to reconcile, the runs to playback, a new step 7 that opens them (later steps renumbered), and its Boundaries, Reads, Writes, Stops when, and Never; its row in `.agents/skills/README.md` and its line in `docs/build-any-ai-application.md` follow. No script code changes. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0036.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `update-contracted-products` record mode marks each line whose catalog product was not in force before the form as a new purchase, lists in its playback the runs that product's `## Onboarding` entries open, and after confirmation opens each in the client's `process-runs.md` at Stage 1 or at the named stage, with Status Notes naming the product and order form and no decision row; a process already in flight is not opened twice and the operator decides, and an entry naming no process opens nothing and is reported. `formats/clients/process-runs.md` moves to version 3 with the entry-stage rule, both practice clients' `process-runs.md` are migrated, and `formats/system/product.md`, `clients/AGENTS.md`, `.agents/skills/README.md`, and `docs/build-any-ai-application.md` follow. The fresh-context review found no miss. Left for later: `setup-client` step 3 still says no process run starts during onboarding, which a product with Onboarding entries now makes untrue; the row kept `setup-client` out of scope.

# APP-0037
## Title
Included no-charge products and default discounts on order forms

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
A catalog product can be included at no charge: a Standard Price of `0.00` marks an included product, order forms carry its line at `0.00` with the PDF printing "Included", and `0.00` is accepted only on such a product. A product can also carry default discounts, each a condition such as a minimum term and a whole-number percentage, shown on the order form as its own discount line under the product line, applied automatically when the condition holds, removable only with a decision row, and subtracted in the totals.

Source: arcbound's APP-0067, APP-0070

### Problem and Trigger
Two kinds of order line cannot be expressed today. An organization that includes standard services in every contract, such as a planning meeting or a quarterly review, has no way to show them as included at no charge, and an organization that discounts a product when a condition holds, typically a longer term, must negotiate it on every form as a one-off price. Not yet seen in this repository; it affects whoever drafts order forms and the clients who read them.

### Desired Outcome
- A product whose Standard Price is exactly `0.00 <CODE> <Frequency>` is an included product; an included product is always `0.00`, and `0.00` is allowed only on one.
- `setup-order-form` proposes every active included product on each new and renewal form, and on a change order only when the client does not already hold it in force; the operator may drop one. The line is quantity 1 at `0.00`, the PDF prints "Included" in place of a zero amount, totals are unaffected, and `contracted-products.md` records Unit Price `0.00`.
- A product carries `## Default Discounts`: `None`, or a table of Condition and Discount, the Condition from a vocabulary whose first entry is `Term of at least <N> months` and the Discount a whole-number percentage of the Standard Price. `update-product` interviews for it, and it is internal like Price Options, never published.
- When a discount's condition holds, `setup-order-form` adds it automatically as its own line directly under the product line, with a negative amount and labelled with the condition, subtracts it from the totals of that frequency, and drops it when the term no longer qualifies; removing a qualifying discount needs a decision row with Area `Contracted Products`.
- A catalog default discount is pre-approved and does not trigger the Price Floor gate; any further cut goes through the existing gate.
- A signed discount is its own row in `contracted-products.md`, with the product's Name, Specification `Default discount: <Condition>`, and a negative Unit Price, allowed only on such a row.
- Checked by drafting a form with an included product and a qualifying term discount and finding the "Included" line, the discount line, and the totals, and by `check.py` refusing `0.00` on a product that is not included.

### In Scope
- The included-product rule on `0.00` Standard Prices, and included lines on new, renewal, and change order forms.
- `## Default Discounts` on products, its Condition vocabulary, and its interview in `update-product`.
- Discount lines on the order form and in the totals, their removal rule, and their relation to the price gate.
- Discount rows in `contracted-products.md`.

### Out of Scope
- Negotiated discount lines beyond the catalog default.
- Conditions other than a term length, and fixed-amount discounts.
- Migrating already-signed rows or re-signing anything.
- Any rule that ties a discount to an early-exit override.

### Mechanisms and Records Affected
- `formats/system/product.md`: `## Default Discounts`, its Condition vocabulary, and the `0.00` included-product rule, with a `format_version` bump.
- `formats/external/order-form.md`: included lines and discount lines.
- `formats/clients/contracted-products.md`: discount rows with a negative Unit Price, with a `format_version` bump.
- `.agents/skills/update-product`, `setup-order-form`, `update-contracted-products`, and `report-product-catalog`, and their rows in `.agents/skills/README.md`.
- `scripts/check.py` and `scripts/tests/test_check.py`.
- The practice clients' files of a changed format, migrated to the new versions.

### Constraints
- The existing price gate holds for every price other than a catalog default discount.
- Default discounts, like Price Options, Price Floor, and Floor Approver, are never published to the Trust Center.
- A signed order form PDF is stored exactly as signed.
- Client isolation holds.

### Why Held
No products are recorded in this repository yet. It becomes urgent when the catalog gets its first included service or term discount.

### Open Points
None

## Refined Requirement
When a product's Standard Price is exactly `0.00 <CODE> <Frequency>` it is an included product: its Price Options, Price Floor, Floor Approver, and Default Discounts are `None`, no other catalog price line is ever `0.00`, and `update-product` refuses to change a product between included and priced while a client holds it in force (retire it and add a new product instead). `setup-order-form` proposes every active included product on each New Order and Renewal, and on a Change Order only when the client does not hold it in force; the operator may drop one with no decision row. The line is quantity 1 at `0.00 <CODE>`, prints `Included` in its Unit Price and Line Total cells, leaves the totals unchanged, and is recorded in `contracted-products.md` at Unit Price `0.00`; a line of a product that is not included is never `0.00`. `formats/system/product.md` (version 4) adds `## Default Discounts` after `## Floor Approver`: `None` or a table `Condition | Discount`, the Condition from a new Discount Conditions vocabulary whose only entry is `Term of at least <N> months`, unique within the product, and the Discount a whole-number percentage from 1% to 99% of the Standard Price; it is `None` on an included product or one whose Standard Price is `None`, is internal, and is never published. A term of at least N months holds when the line's End is on or after its Start plus N calendar months minus one day. On a product line at the Standard Price, `setup-order-form` adds the qualifying discount with the highest percentage (discounts never stack) as its own line directly under it: the product's Name, Specification `Default discount: <Condition>`, the product line's Quantity, Unit, Frequency, Start, and End, and Unit Price minus the percentage of the Standard Price, rounded half up to two decimals. It subtracts from that currency and Frequency's total and the contract value, changes or drops when the term changes, needs no decision row and no Price Floor check, and removing a qualifying one needs a decision row with Area `Contracted Products`. A line at a Price Option or any other price carries no default discount and goes through the existing gate, so a deeper cut is a concession as today. `formats/external/order-form.md` goes to version 3. `formats/clients/contracted-products.md` (version 4) records a signed discount as its own row with the product's Name, Specification `Default discount: <Condition>`, and a negative Unit Price, allowed only on such a row; a `0.00` Unit Price in force must name an included product; a discount row follows its product line, opens no onboarding run, and `report-client-status` flags it only through its product line. `check.py` enforces the product and contracted-products rules and the practice client migrates.

## Acceptance Criteria
1. `formats/system/product.md` is version 4 with `## Default Discounts`, the Discount Conditions vocabulary starting `Term of at least <N> months`, whole-number percentages, and the included-product rule; `check.py` errors on `0.00` on a Price Option or Price Floor, on an included product with options, a floor, or discounts, and on a malformed or duplicate discount.
2. `setup-order-form` proposes active included products on New Order and Renewal forms, and on a Change Order only when not held in force; the operator may drop one; the line is quantity 1 at `0.00`, prints `Included`, and leaves the totals unchanged.
3. `setup-order-form` adds the best qualifying default discount as its own negative line directly under a Standard Price product line, labelled `Default discount: <Condition>`, subtracts it from that frequency's total, drops it when the term no longer qualifies, and requires a decision row to remove a qualifying one.
4. A default discount needs no decision row and no Price Floor check; every other price still goes through the gate.
5. `formats/clients/contracted-products.md` is version 4; `check.py` accepts a discount row with a negative Unit Price, refuses a negative Unit Price on any other row, and refuses a `0.00` Unit Price in force on a product that is not included; the practice client's file is migrated.
6. `update-product` interviews for Default Discounts, `report-product-catalog` marks it Internal, and the Trust Center publish never shows it (scripts/tests/test_publish_trust_center.py proves it).
7. `update-contracted-products` records an `Included` line at `0.00` and a discount line as its own row.
8. Walking `setup-order-form` through a New Order with an included product and a 24-month line of a product with `Term of at least 12 months | 10%` yields the `Included` line, a minus 10 percent discount line under the product line, and a monthly total net of the discount.
9. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
No root `AGENTS.md` or process change. `formats/system/product.md` goes to version 4 (Default Discounts, Discount Conditions, the included-product rule), `formats/external/order-form.md` to version 3 (included and discount lines, totals), and `formats/clients/contracted-products.md` to version 4 (discount rows, `0.00` rows); the practice established client's contracted products file migrates, and the WordPress record in `system/external-systems.md` lists Default Discounts as unmapped. `update-product`, `setup-order-form`, `update-contracted-products`, `report-product-catalog`, and `report-client-status` follow, with the first four rows in `.agents/skills/README.md`. `scripts/check.py` checks Default Discounts, included products, and discount and `0.00` contracted rows, with tests in scripts/tests/test_check.py and a not-published check in scripts/tests/test_publish_trust_center.py; `scripts/README.md` describes the new checks. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0037.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `formats/system/product.md` (version 4) makes a `0.00` Standard Price mark an included product (with no price options, floor, approver, or discounts) and adds `## Default Discounts`, a table of Condition (vocabulary: `Term of at least <N> months`) and a whole-number Discount of 1 to 99 percent, never published. `formats/external/order-form.md` (version 3) carries included lines printed "Included" and discount lines directly under their product line, with totals net of discounts. `formats/clients/contracted-products.md` (version 4) records an included line at `0.00` and a discount as its own row with a negative Unit Price and Specification `Default discount: <Condition>`; the practice client is migrated. `update-product` interviews for both and refuses switching a held product between included and priced; `setup-order-form` proposes included products, applies the highest qualifying default discount to a line at the Standard Price without the floor gate, and needs a decision row to remove one; `update-contracted-products`, `report-product-catalog`, `report-client-status`, `system/external-systems.md`, `.agents/skills/README.md`, and `scripts/README.md` follow. `scripts/check.py` enforces the rules, with tests in scripts/tests/test_check.py and scripts/tests/test_publish_trust_center.py. The fresh-context review found no miss.

# APP-0038
## Title
Monthly billing review for finance, billing start dates, and internal client folders

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
A monthly Billing Review drafts for finance, with no amounts, every contracted line that starts, continues, stops, or changes; a billing-start condition is captured at signature; every fee change traces to a recorded decision; exits and pauses send finance a stop-billing note. The organization's own internal work may run as a client folder marked Internal, which billing and renewal notices skip while every other process treats it as any client.

Source: arcbound's APP-0110, APP-0153

### Problem and Trigger
Nothing gives finance a periodic view of which contracted lines start, continue, stop, or change, so billing depends on someone reading each client's `contracted-products.md`. A line can be billed before the client should pay or after service ends, and a fee change agreed verbally can reach finance without a record. Not yet seen in this repository; it affects finance, the account owner, and the client.

### Desired Outcome
- `process/management.md` holds a monthly `Billing Review` process owned by `customer-success-manager`, run in each month for the coming month, whose Stage Skill is a new skill or a mode of an existing one, settled by the overlap review.
- Each run drafts one Gmail draft, sent by a person, to the Billing Email in `system/organization.md`, publishes the same content as a private Claude artifact, and marks its row in `system/management-checklist.md`; no amount appears anywhere.
- For each Active client whose Account Type is `Client`, it lists every contracted line that starts, continues, stops, or changes in the coming month, by product and order form with dates; each fee change recorded in the month; each auto-renewal whose notice deadline is coming up; and each exit or pause date.
- `contracted-products.md` gains a `Bills From` column (`Starts` by default, a `YYYY-MM-DD` date, or `On Confirmation`), captured at signature by `update-contracted-products`; an `On Confirmation` line is listed as not yet billable until a decision row records the date billing starts.
- `AGENTS.md` states that a fee changes only through a change order or a decision row recording the client's agreement, a verbal reduction, waiver, or credit having no effect until recorded; and that no cost paid to a third party for a client is incurred or passed on without the client's written approval, recorded as a decision row.
- `update-client-engagement` drafts a stop-billing note to finance at an exit or a pause, naming the last day of service or the pause dates and each line affected, and the next Billing Review lists it.
- `client.md` gains `## Account Type` (`Client` or `Internal`). An internal folder needs no signed order form, its lines are `0.00`, Billing Review lists it only as "Internal, not billed", and no renewal notice or stop-billing note is drafted for it; every other process treats it as any client.
- Checked by running Billing Review over a practice client with a starting line, an `On Confirmation` line, an auto-renewal inside its notice window, and a recorded fee change, and over an internal folder, and finding each listed correctly with no amount.

### In Scope
- The Billing Review process, its Stage Skill, its finance draft, artifact, and checklist row.
- The `Bills From` column and its capture at signature.
- The fee change and third-party cost rules.
- Stop-billing notes at exit and pause.
- The `## Account Type` field and the internal-folder exceptions.

### Out of Scope
- Invoicing, payment processing, and collections.
- Any amount in a draft, an issue, or a working file.
- Prepaid hour or unit balances, which need an hours record.
- Changing what a signed order form says.

### Mechanisms and Records Affected
- `AGENTS.md`: the fee change and third-party cost rules, with a version bump.
- `process/management.md`: the `Billing Review` process, with a version bump, and `process/README.md`.
- `formats/clients/contracted-products.md` (`Bills From`) and `formats/clients/client.md` (`## Account Type`), each with a `format_version` bump, and the practice clients' files migrated (`Bills From` `Starts`, Account Type `Client`).
- `system/management-checklist.md`.
- The Billing Review Stage Skill, `update-contracted-products`, `update-client-engagement`, `setup-client`, and `.agents/skills/README.md`.
- `scripts/check.py` and `scripts/tests/test_check.py`.

### Constraints
- No amount, payment detail, or invoice number is written to a draft, an issue, a working file, or the repository.
- A signed order form PDF is stored exactly as signed, and the signed form wins over any captured value.
- Client isolation holds: each client's lines are read from its own folder.
- A person sends every draft; the agent never sends.
- APP-0037's rule that `0.00` is allowed only on an included product gains an exception for internal folders; whichever of the two is built second reconciles it.

### Why Held
No clients are billed through this repository yet. It becomes urgent when the first real client signs.

### Open Points
None

## Refined Requirement
`process/management.md` (version 3) gains the Management process `Billing Review`, owned and supervised by `customer-success-manager`, Monthly, reporting to `customer-success-manager` in `system/management-checklist.md`, whose two stages (Prepare Billing Review, Record Completion) name the new Stage Skill `management-review-billing` (group `management`); its checklist Period is the month it is run in and it covers the month after. The skill reads each client folder in its own pass, in client-name order, never compared: an `Internal` folder is listed only as "Internal, not billed"; a `Client` folder lists every contracted line that starts (by Bills From), continues, stops, or changes in the coming month by product and order form with dates, each `On Confirmation` line as not yet billable until a `Billing starts` decision row, each `Fee change:` decision row dated in the review month, each `Auto-Renew` line whose notice deadline falls between today and the end of the coming month, and each pause and exit with its dates (exits of folders archived this month or last included). It writes one Gmail draft to the Billing Email in `system/organization.md` that a person sends, the same content as one private Claude artifact, and one checklist row; no amount, price, payment detail, or invoice number appears anywhere. A practice run covers only practice folders, writes only `tmp/`, and logs nothing. `formats/system/process.md` (version 9) lets a Management process review every client's records on a rhythm. `formats/clients/contracted-products.md` (version 5) adds `Bills From` after `Starts` (`Starts`, a `YYYY-MM-DD` date, or `On Confirmation`), captured at signature by `update-contracted-products` from the form or, where the form is silent, the operator's word, never contradicting the form; a fee may also change by a `Fee change:` decision row, which never edits a line. `formats/clients/client.md` (version 10) adds `## Account Type` (`Client` or `Internal`) after `## Engagement Status`; reconciling APP-0037, an Internal folder needs no signed order form, its lines carry Unit Price `0.00 <CODE>`, Source `Internal`, and Agreement `None`, and `Internal` is never a Source in a Client folder, where `0.00` stays allowed only on an included product; `update-contracted-products` records an Internal folder's lines from the operator's word, and no renewal notice or billing note is drafted for it. `formats/clients/decision-log.md` (version 8) adds three labelled rows with Area `Contracted Products` and no amount: `Fee change:`, `Billing starts YYYY-MM-DD: <line>, order form <file>.pdf`, and `Third-party cost approved:`. Root `AGENTS.md` (global context version 5) states that a fee changes only through a signed change order or a decision row recording the client's written agreement, a verbal reduction, waiver, or credit having no effect until recorded, and that no third-party cost for a client is incurred or passed on without the client's written approval recorded as a decision row. `update-client-engagement` drafts a billing note to finance at a pause and an exit naming the dates and each line affected; `setup-client` asks for the Account Type; `report-client-status` flags no renewal notice for an Internal folder. Out of scope: invoicing, payment, collections, prepaid balances, a note at resume, and any change to a signed form.

## Acceptance Criteria
1. `process/management.md` holds `# Billing Review` with owner and Supervisor Role `customer-success-manager`, Default Cadence Monthly, `## Reporting`, and both stages naming Stage Skill `management-review-billing`; `process/README.md` lists it and `check.py` passes.
2. `management-review-billing` drafts one Gmail draft to the Billing Email, publishes the same content as a private Claude artifact, and appends one row to `system/management-checklist.md`; nothing it writes holds an amount.
3. For each Client folder it lists the lines that start, continue, stop, or change in the coming month by product and order form with dates, each fee change recorded in the month, each auto-renewal whose notice deadline is coming up, and each pause and exit date; an Internal folder appears only as "Internal, not billed".
4. `contracted-products.md` has a `Bills From` column (`Starts`, a date, or `On Confirmation`) captured at signature by `update-contracted-products`, and an `On Confirmation` line is listed as not yet billable until a `Billing starts` decision row records the date.
5. `AGENTS.md` states the fee change rule and the third-party cost rule.
6. `update-client-engagement` drafts a billing note to the Billing Email at a pause and at an exit, naming the pause dates or the last day of service and each line affected, and the next Billing Review lists it.
7. `client.md` has `## Account Type`; an Internal folder needs no signed order form, its lines are `0.00` with Source `Internal`, `check.py` accepts that only in an Internal folder, and no renewal notice or billing note is drafted for it.
8. A practice run of Billing Review over practice-established-client (a starting line, an `On Confirmation` line, an auto-renewal inside its notice window, and a recorded fee change) and practice-internal-work lists each correctly with no amount.
9. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
Root `AGENTS.md` and `formats/system/global-context.md` go to version 5 with the fee change and third-party cost rules, and the `# Never` summary in `docs/build-any-ai-application.md` follows. `process/management.md` goes to version 3 with `Billing Review`, with `process/README.md` and `process/AGENTS.md`. Formats: `formats/system/process.md` version 9 (Management scope), `formats/clients/client.md` version 10 (`## Account Type`), `formats/clients/contracted-products.md` version 5 (`Bills From`, fee change by decision row, the Internal-folder exception), and `formats/clients/decision-log.md` version 8 (labelled rows). Active data: both practice clients migrate (Account Type `Client`, Bills From `Starts`); practice-established-client gains a fictional signed change order with a starting line, an `On Confirmation` line, and an auto-renewing trial inside its notice window, a `Fee change:` decision row, and a Gap seed; a new fictional practice-internal-work folder is Internal with an empty issue seed; `clients/README.md` and the customer-success-manager record in `system/user-roles.md` follow, and `clients/AGENTS.md`. Skills: the overlap and conformance review (run in the implementing context, no subagent tool being available) found no existing skill or mode that fits and verdict Conforms, so the new `management-review-billing` (group `management`, roles `customer-success-manager`) is added; `update-contracted-products`, `update-client-engagement`, `setup-client`, and `report-client-status` change as above (Conforms), with `.agents/skills/README.md` and a run of `scripts/setup-scripts.py`. `scripts/check.py` checks Account Type, Bills From, the Internal-folder exception, and the labelled decision rows, with tests in scripts/tests/test_check.py and `scripts/README.md`. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0038.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `process/management.md` (version 3) adds the monthly `Billing Review` process, owned and supervised by `customer-success-manager`, whose two stages are run by a new skill, `management-review-billing` (group management): each client folder is read in its own pass and the coming month's starting, continuing, stopping, and changing lines, recorded fee changes, billing starts, third-party cost approvals, upcoming auto-renewal deadlines, pauses, and exits go, with no amount, to one unsent Gmail draft to the Billing Email and a private Claude artifact, and the run is logged in `system/management-checklist.md`. Root `AGENTS.md` and `formats/system/global-context.md` (version 5) state the fee change and third-party cost rules. `formats/clients/contracted-products.md` (version 5) adds `Bills From` (`Starts`, a date, or `On Confirmation`) and the Internal-folder exception to APP-0037's `0.00` rule; `formats/clients/client.md` (version 10) adds `## Account Type` (Client or Internal); `formats/clients/decision-log.md` (version 8) defines the fee change, billing start, and third-party cost rows; `formats/system/process.md` (version 9) lets a Management process review every client one at a time. `update-contracted-products`, `update-client-engagement` (billing note at pause and exit), `setup-client`, and `report-client-status` follow; practice clients are migrated and a fictional `practice-internal-work` folder is added; `process/README.md`, `process/AGENTS.md`, `clients/README.md`, `clients/AGENTS.md`, `system/user-roles.md`, `.agents/skills/README.md`, `scripts/README.md`, and `docs/build-any-ai-application.md` follow; `scripts/check.py` checks the new fields, with tests in scripts/tests/test_check.py. The fresh-context review confirmed the new skill against the overlap and conformance review and found no miss; the process text was aligned to name the third-party cost rows and archive notes the skill reads. Left open for the operator: `formats/system/management-checklist.md` defines Period as the period a review covers, while Billing Review logs the month it is run in for the following month.

# APP-0039
## Title
Process comes first: skills carry out only stages a process defines, checked when a skill is added or changed

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
A skill carries out only a stage a process defines, or work such a stage calls for, or is a shipped procedure that carries its own stage rules. `add-to-backlog`, `improve-process`, `upgrade-app`, and the overlap review refuse a new or changed skill that conflicts with a current process until the process changes first. Every existing skill is audited against its processes once.

Source: arcbound's APP-0121

### Problem and Trigger
The repository already states the rule in part, but nothing enforces it when a skill is added or changed:
- Root `AGENTS.md` → `# Every File` says that when a process and a skill disagree, the process states the business intent and the skill is brought to it. That settles a disagreement after it exists; it does not stop a skill that conflicts with a process from being added, nor say that a wanted change to what a stage does goes to the process first.
- `.agents/skills/AGENTS.md` says a skill executes a stage of a process in `process/` or is a shipped procedure that carries its own stage rules, and does not quietly widen the process. It does not name work a stage calls for, and it names no check.
- The overlap review, written the same way in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app`, runs only before a new skill is created and checks only that no existing skill or mode covers the work and that the name follows the convention. It never asks whether the skill conforms to a current process, and a changed skill gets no review at all.
- No audit has checked the 25 skills under `.agents/skills/` against `process/management.md`.
Not yet seen as a conflict in this repository, whose one process, Application Health Review, names `review-application-health` for both stages. The risk grows as an organization adds processes and skills; it affects the System Administrator who changes mechanisms and every role whose stages a conflicting skill would bypass.

### Desired Outcome
- Root `AGENTS.md` and `.agents/skills/AGENTS.md` state that a skill carries out only a stage a process defines, work such a stage calls for, or a shipped procedure that carries its own stage rules, and that a new or changed skill that conflicts with a current process is not added or changed until the process changes first through `improve-process`.
- The overlap review checks conformance as well as overlap, and runs for a changed skill as well as a new one; `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` each refuse a conflicting skill and send the change to the process first.
- A one-time fresh-context audit lists every skill under `.agents/skills/` with the process stage it carries out, or that it is a shipped procedure carrying its own stage rules, and a verdict; every conflict found is fixed in the same change.
- Checked by proposing a skill change in `improve-process` that contradicts a stage of `process/management.md` and finding it refused with the process named, by reading the audit table in the item's Resolution, and by `python3 scripts/check.py` passing.

### In Scope
- The rule in root `AGENTS.md` → `# Every File`, next to the existing process-and-skill sentence, and in `.agents/skills/AGENTS.md`.
- Extending the overlap review in the four skills that carry it to check conformance with current processes and to cover changed skills.
- The refusal in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app`, sending the change to the process first.
- The one-time audit of every existing skill, with each conflict fixed in this change.

### Out of Scope
- A `scripts/check.py` test for conflicts: a conflict is a judgment, enforced at review.
- Retiring any skill for its content; the audit decides only conformance.
- Changing what any process does, except where the audit finds a process must change for a skill to conform and the operator approves it.

### Mechanisms and Records Affected
- Root `AGENTS.md`: one rule added under `# Every File`; `formats/system/global-context.md` is unchanged, so no version bump.
- `.agents/skills/AGENTS.md`: the rule and the extended overlap review.
- `.agents/skills/add-to-backlog/SKILL.md`, `.agents/skills/improve-process/SKILL.md`, `.agents/skills/setup-application/SKILL.md`, `.agents/skills/upgrade-app/SKILL.md`, and their rows in `.agents/skills/README.md` where what they read or stop on changes.
- Any skill the audit finds in conflict, and `process/management.md` and `process/README.md` only if the audit requires a process change.
- No format changes shape, and no active documents are migrated.

### Constraints
- The existing order of authority holds: the format wins on structure, the process states the business intent, and the skill is brought to both.
- Shipped procedures that carry their own stage rules stay allowed without a process document.
- History rows and earlier backlog rows are never edited.

### Why Held
Only one process exists and its skill conforms. It becomes urgent when an organization adds its first lifecycle stage file beyond `process/management.md`.

### Open Points
None

## Refined Requirement
A skill carries out only a stage a process in `process/` defines, work such a stage calls for, or a shipped procedure that carries its own stage rules; root `AGENTS.md` (`# Every File`) and `.agents/skills/AGENTS.md` say so, and that a new or changed skill that conflicts with a current process waits until the process changes first through `improve-process`. The overlap review in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` becomes one overlap and conformance review: it runs for a new skill and for a change to what an existing skill does, reads every lifecycle stage file, and gives a `Conforms` or `Conflicts` verdict naming the process and stage. Each of the four gains a Process first boundary: `improve-process` puts the process change ahead of the skill and waits for the operator's approval; `add-to-backlog` captures the process change first; `setup-application` hands the change to `improve-process`; `upgrade-app` leaves the skill unchanged and reports it. The rule is enforced at review, so `scripts/check.py`, the formats, and the root `AGENTS.md` version are unchanged. A one-time fresh-context audit of all 25 skills runs in this change; a conflict a skill change can fix is fixed by bringing the skill to its process, and one that needs a process change is reported to the operator, since a process changes only with the operator's approval.

## Acceptance Criteria
1. Root `AGENTS.md` `# Every File` and `.agents/skills/AGENTS.md` state the rule and that a conflicting new or changed skill waits until the process changes first through `improve-process`.
2. The overlap review in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` is the same overlap and conformance review, runs for new and changed skills, reads every lifecycle stage file, and returns a `Conforms` or `Conflicts` verdict naming the process and stage.
3. Each of the four skills refuses a conflicting skill change and sends it to the process first.
4. A proposed `improve-process` change to `review-application-health` that records completion without the operator's confirmation yields `Conflicts` naming Application Health Review and its Review Application Health stage, and is held until the process changes.
5. The audit lists every skill with its process stage or shipped-procedure status and a verdict, and each conflict found is fixed or reported to the operator as needing a process change.
6. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
Root `AGENTS.md` gains one `# Every File` bullet (no version bump). `.agents/skills/AGENTS.md` widens the rule, adds Process comes first, and extends the overlap rule to changed skills and conformance. The four skills replace the Overlap review bullet with the Overlap and conformance review and add a Process first bullet and a Never line; `improve-process` step 2 lists each skill's verdict, and `upgrade-app` reads the local `process/` files and runs the review in step 4. Audit fixes: `review-application-health` waits for the operator's confirmation that the review is complete; `setup-my-account` reminders name the Process Skill or else the first Stage Skill and carry no logging rule. `.agents/skills/README.md` rows and its Adding a skill paragraph follow. No process, format, data, or script change. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0039.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. Root `AGENTS.md` and `.agents/skills/AGENTS.md` state that a skill carries out only a stage a process defines, work such a stage calls for, or a shipped procedure that carries its own stage rules, and that a new or changed skill conflicting with a current process waits until the process changes first. `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` replace the overlap review with one identical overlap and conformance review, run for a new skill and for a change to what a skill does, with each skill's own Process first refusal; `.agents/skills/README.md` follows. The one-time audit of all 25 skills found 23 conforming; `review-application-health` now waits for the operator's confirmation that the review is complete, as Stage 1 requires, and `setup-my-account` reminds about Management runs by the process's Process Skill without logging them, as `process/management.md` requires. One conflict needs a process change and stays open for the operator: `review-application-health` writes `None` for the checklist's Report while Stage 2 of `process/management.md` names the report path. The fresh-context review found no miss; the naming rule's mention of the review was renamed.

# APP-0040
## Title
Fallback when Gmail or Drive refuses a file: save the draft with links and hand the operator the exact file and folder

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
When a Gmail draft attachment or a Drive upload is refused because the file was given as a file reference, the skill retries once with the file inline when it is under a size limit. Otherwise it still saves the Gmail draft with links and without "attached" wording, and hands the operator the exact file, its local path, and the destination Drive folder and file name, instead of stopping silently. The rule lives once, in the `gmail` and `google-drive` records, and the skills that upload or attach a file point to it.

Source: arcbound's APP-0139

### Problem and Trigger
In a cloud agent session, the app running the session can refuse a Drive upload or a Gmail attachment given as a file reference before it reaches the service, so nothing is uploaded and no draft is saved. Two skills here upload or attach a generated file:
- `report-client-status` exports the client-facing PDF to `Reports/YYYY-MM/` in the client's Drive folder and drafts a Gmail message "attaching or linking the PDF".
- `setup-order-form` exports the unsigned form to `Order Forms/` in the client's Drive folder before drafting its cover email.
Each already says to give the user the PDF and the exact path when the agent cannot write to Drive, but neither retries inline, neither says what the draft does when there is neither an attachment nor a Drive link, nothing stops a draft from saying a file is attached when none is, and the rule is written in each skill rather than once. The `gmail` and `google-drive` records in `system/external-systems.md` say nothing about a refused file route. `update-contracted-products`, `process-meeting-notes`, `update-client-engagement`, and `update-client-owner` draft email but attach or upload no file. Not yet seen in this repository; it affects every user who sends a client deliverable or an order form from a cloud session.

### Desired Outcome
- The `gmail` and `google-drive` records' Coordination Guidance state the fallback: when a file reference is refused, retry once with the file inline if it is under the size limit the record names; otherwise save the Gmail draft with whatever Drive or folder links exist and no wording that a file is attached, and tell the operator the file not sent or uploaded, its local path, and the Drive folder and file name it belongs in.
- `report-client-status` and `setup-order-form` follow the records at their export and draft steps instead of each carrying its own fallback.
- Nothing fails silently: each run either uploads and attaches, or ends with a saved draft (where the skill drafts one) and that exact hand-off.
- Checked by running a Drive upload and a Gmail draft with an attachment in a cloud session, through each of the two skills, and finding either success or a saved draft with no "attached" wording and the hand-off message.

### In Scope
- The fallback in the `gmail` and `google-drive` records, including the size limit for an inline retry: a refused file is retried inline once when it is at most 20 MB (the operator's choice at triage).
- The rule that a draft never says a file is attached when nothing is attached.
- Pointing `report-client-status` and `setup-order-form` to the records at their export and draft steps.

### Out of Scope
- How the agent environment itself handles file references, which is outside the repository.
- Sending anything automatically.
- Skills that draft email without uploading or attaching a file.

### Mechanisms and Records Affected
- `system/external-systems.md` → `gmail` and `google-drive` Coordination Guidance; `formats/system/external-systems.md` is unchanged.
- `.agents/skills/report-client-status/SKILL.md` and `.agents/skills/setup-order-form/SKILL.md`.
- No format changes shape, and no active documents are migrated.

### Constraints
- A person sends every draft; the agent never sends.
- A Claude artifact or a chat answer is never the delivery to a client; the PDF in the client's own Drive folder is.
- Client isolation holds: a file goes only to its own client's folder and thread.
- No credential, price, or payment detail goes into an issue or a hand-off note.
- The Drive connector changes only the files it created.

### Why Held
A hand workaround exists: the operator uploads or attaches the file by hand. It becomes urgent when a client delivery or an order form is delayed because of it.

### Open Points
None

## Refined Requirement
When the app running a session refuses a Drive upload or a Gmail attachment given as a file reference, the agent retries once with the file inline when it is at most 20 MB. When that retry is refused too, or the file is larger, the agent still saves the Gmail draft where the skill drafts one, with whatever Drive file or folder link exists and no wording that a file is attached, and hands the operator the exact file not sent or uploaded, its local path, and the Drive folder and file name it belongs in. A Gmail draft never says a file is attached when nothing is attached. The rule lives once, in the Coordination Guidance of the `gmail` and `google-drive` records in `system/external-systems.md`; `report-client-status` step 6 and `setup-order-form` steps 8 and 10 point to those records instead of carrying their own fallback. The retry happens once and is not repeated by another route, the hand-off holds no credential, price, or payment detail, and the file goes only to its own client's folder and thread. No process, format, script, or `AGENTS.md` changes.

## Acceptance Criteria
1. The `gmail` and `google-drive` records' Coordination Guidance state the fallback once: one inline retry for a refused file of at most 20 MB; otherwise a saved draft with the existing links and no attached wording, and a hand-off naming the file, its local path, and the Drive folder and file name.
2. The `gmail` record says a draft never says a file is attached when nothing is attached.
3. `report-client-status` and `setup-order-form` point to the records at their export and draft steps and carry no fallback of their own.
4. Each run of either skill ends with the file uploaded and attached or linked, or with a saved draft (where the skill drafts one) and the exact hand-off; nothing fails silently.
5. A Drive upload and a Gmail draft with an attachment in a cloud session, through each skill, end in success or in a saved draft with no attached wording and the hand-off (checked at use, outside the repository).
6. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
`system/external-systems.md`: the `gmail` record gains a Refused attachment bullet (one inline retry at most 20 MB, else a saved draft with links and no attached wording, and the hand-off) and the never-say-attached rule; the `google-drive` record gains a Refused upload bullet (one inline retry at most 20 MB, else the hand-off naming the file, local path, Drive folder, and file name, with any draft following the `gmail` record); header updated. `report-client-status` step 6 and `setup-order-form` steps 8 and 10 replace their own fallback wording with a pointer to those records and report either the upload or the saved draft and hand-off. No process, format, data migration, subtree `AGENTS.md`, or script change. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0040.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. The `gmail` record in `system/external-systems.md` gains Attached wording (a draft says a file is attached only when it is) and Refused attachment (one inline retry for a file of at most 20 MB, the operator's choice at triage; otherwise the draft is saved with any links and no attached wording, and the operator gets the file, its local path, and the Drive folder and file name); the `google-drive` record gains Refused upload with the same retry and hand-off and no retry by another route. `report-client-status` and `setup-order-form` follow the records instead of carrying their own fallback. The fresh-context review found no miss. A real refused upload or attachment is checked when the skills are next used.

# APP-0041
## Title
A convenience-exit override on an order form must carry a priced flexibility line or a recorded pricing exception

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
When an order form overrides the Master Subscription Agreement to let the client end subscription services early for convenience, the form must carry a flexibility line priced by policy, or a pricing exception recorded as a decision row approved by the Floor Approver role; `setup-order-form` refuses to export the form otherwise.

Source: arcbound's APP-0181

### Problem and Trigger
The Master Subscription Agreement gives the client no right to end Subscription Software or Subscription Services early for convenience (Section 9), but an order form may vary Sections 9.2 through 9.4 as a Permitted Override (Section 3.4 of `system/legal/master-subscription-agreement.md`). `setup-order-form` step 3 accepts any such override that Section 3.4 lists, at the standard price, so the organization carries the risk of an early exit for free and nothing records that it chose to. Not yet seen in this repository, which records no products or order forms; it affects the Sales Representative and Customer Success Manager who draft order forms, and the organization's revenue.

### Desired Outcome
- The policy price of early-exit flexibility lives in the catalog: one active product in `system/products/` is marked by a new product field as the convenience-exit flexibility product, its Standard Price is the policy price (Price Options may hold a second tier, such as a dated opt-out against an exit at any time on notice), and its Price Floor and Floor Approver are set.
- In step 3, `setup-order-form` asks of each override of Sections 9.2 or 9.3 whether its wording lets the client end a subscription line (Contract Category `Subscription Software` or `Subscription Services`) before the end of its Subscription Term for convenience. When it does, the skill proposes the flexibility product as its own line on the form, priced through the existing price gate.
- The form may leave the line out, or price it below the flexibility product's Price Floor, only as a pricing exception: one row in `clients/<slug>/decision-log.md` with Area `Contracted Products` and Source `operator`, opening `Pricing exception: convenience exit:`, naming the form, the override, and the approval in so many words of a user holding the flexibility product's Floor Approver role, with the reason.
- `setup-order-form` refuses to export a form that carries a convenience-exit override with neither the line nor the exception row; it stops when no active product is marked as the flexibility product.
- It applies to new orders, renewals, and change orders that add the right; forms already signed are untouched.
- Checked by drafting a practice form with a convenience-exit override and finding the flexibility line proposed at its policy price, by drafting one with the override and no line and finding the export refused, and by drafting one with an exception row and finding it exported.

### In Scope
- The product field that marks the flexibility product, its rules (at most one active product marked; a Price Floor and Floor Approver required on it), and its interview in `update-product`.
- The convenience-exit question for overrides of Sections 9.2 and 9.3 in `setup-order-form` step 3, the proposed flexibility line, and the export refusal.
- The pricing exception decision row and its wording.

### Out of Scope
- Changing the Master Subscription Agreement's default, which gives no termination for convenience of subscriptions.
- Repricing any signed form, and One-Time Services, which Section 9.4 already lets the client end on notice.
- Any percentage or figure for the flexibility price; the operator sets it on the product.
- A shorter Subscription Term with no early-exit right.
- Default discounts (APP-0037), which exclude early-exit ties from their scope.

### Mechanisms and Records Affected
- `formats/system/product.md`: the flexibility-product field and its rules, with a `format_version` bump; `system/products/` holds no products, so no product file migrates.
- `.agents/skills/setup-order-form/SKILL.md` (step 3, the export refusal, the decision row, and its Boundaries and Never lists), `.agents/skills/update-product/SKILL.md`, and `.agents/skills/report-product-catalog/SKILL.md`, and their rows in `.agents/skills/README.md`.
- `formats/clients/decision-log.md`: no shape change; the exception row uses Area `Contracted Products`.
- `scripts/check.py` and `scripts/tests/test_check.py`: the product field and the at-most-one rule.

### Constraints
- An override stays within the Permitted Overrides of Section 3.4; any other variation is still refused.
- The existing price gate holds for the flexibility line as for any line, and every price other than the Standard Price is still a decision row.
- The flexibility product's price, Price Floor, and Floor Approver are never published to the Trust Center; it has a product terms page like any product on a form.
- No price appears in a GitHub issue; a signed order form PDF is stored exactly as signed; client isolation holds.
- Related to APP-0037 (default discounts), which leaves early-exit ties out of its scope; neither waits on the other.

### Why Held
No products or order forms are recorded in this repository yet. It becomes urgent before the first order form that asks for an early-exit right.

### Open Points
None

## Refined Requirement
When an order form overrides Section 9.2 or 9.3 of the Master Subscription Agreement so the client may end a `Subscription Software` or `Subscription Services` line before the end of its Subscription Term for convenience, the form carries a priced flexibility line or a recorded pricing exception. `formats/system/product.md` goes to version 5 with `## Convenience Exit Flexibility` (`Yes` or `No`) after `## Default Discounts`; `Yes` marks the flexibility product, whose Standard Price is the policy price and is set (not `None`, a placeholder, or `0.00`), whose Price Floor (and so Floor Approver) is set, and whose Default Discounts is `None`; at most one product in `system/products/` is `Yes` (archived products are not counted); the field is internal and never published. In step 3, `setup-order-form` asks of each override of Section 9.2 or 9.3, on any form kind, whether its wording lets the client end such a line (on the form, or for a Change Order on the earlier form it changes) early for convenience; when it does, it stops if no active product is marked, and otherwise proposes the flexibility product as its own line through the existing price gate. Leaving the line out, or pricing it below the flexibility product's Price Floor, is allowed only as a pricing exception: one row in `clients/<slug>/decision-log.md` with Area `Contracted Products` and Source `operator` opening `Pricing exception: convenience exit:` and naming the form, the override, the approval in so many words of a user holding the Floor Approver role, and the reason; for a below-floor line it is also the floor approval row, and the price row is still written. Step 8 refuses to export a form with a convenience-exit override and neither a flexibility line at or above its floor nor the exception row. Signed forms are untouched, and Section 9.4 alone (One-Time Services) does not trigger the question. `formats/external/order-form.md` goes to version 4 with the flexibility line; `update-product` interviews the field, `report-product-catalog` marks it Internal, and the WordPress record lists it as unmapped. `check.py` enforces the field and the at-most-one rule. No product file exists, so none migrates.

## Acceptance Criteria
1. `formats/system/product.md` is version 5 with `## Convenience Exit Flexibility` (`Yes` or `No`) after `## Default Discounts`; `check.py` errors on another value, on a `Yes` product whose Standard Price is `None`, a placeholder, or `0.00`, whose Price Floor is `None`, or whose Default Discounts is not `None`, and on two products in `system/products/` marked `Yes`; an archived `Yes` product is not counted (scripts/tests/test_check.py).
2. `setup-order-form` step 3 asks of each override of Section 9.2 or 9.3 whether it lets the client end a subscription line early for convenience, and on yes proposes the flexibility product as its own line at its Standard Price through the price gate; it stops when no active product is marked.
3. Leaving the line out or pricing it below its floor is allowed only with one `Pricing exception: convenience exit:` decision row (Area `Contracted Products`, Source `operator`) naming the form, the override, the Floor Approver's approval in so many words, and the reason.
4. `setup-order-form` refuses to export a form carrying a convenience-exit override with neither the line nor the exception row; signed forms are untouched; an override of Section 9.4 alone does not trigger the question.
5. `formats/external/order-form.md` is version 4 with the flexibility line and its rule.
6. `update-product` interviews the field and checks its rules, `report-product-catalog` marks it Internal, and the Trust Center publish never shows it (scripts/tests/test_publish_trust_center.py).
7. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
No root `AGENTS.md` or process change. `formats/system/product.md` goes to version 5 (`## Convenience Exit Flexibility` and its rules) and `formats/external/order-form.md` to version 4 (the flexibility line and the export rule); `system/products/` holds no product, so none migrates, and the WordPress record in `system/external-systems.md` lists the field as unmapped. `setup-order-form` (step 3 question, proposed line, exception row in step 7, export refusal in step 8, Boundaries, Writes, and Never), `update-product` (interview and checks), and `report-product-catalog` (Internal field) follow, with their rows in `.agents/skills/README.md`. `scripts/check.py` checks the field and the at-most-one rule, with tests in scripts/tests/test_check.py and a not-published check in scripts/tests/test_publish_trust_center.py; `scripts/README.md` describes the check. Decided in planning: the field name and `Yes`/`No` values, that the flexibility product's Standard Price is set and not a placeholder and its Default Discounts is `None`, and that a Change Order adding the right to lines on its earlier form also triggers the question. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0041.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `formats/system/product.md` (version 5) adds `## Convenience Exit Flexibility` (`Yes` or `No`, never published): at most one active product is marked `Yes`, with a set Standard Price, a Price Floor, and no Default Discounts. `formats/external/order-form.md` (version 4) defines a convenience-exit override (one that lets the client end Subscription Software or Subscription Services lines early under Sections 9.2 or 9.3) and requires a form carrying one to hold the flexibility line or a `Pricing exception: convenience exit:` decision row approved by the product's Floor Approver role. `setup-order-form` asks about it, proposes the line through the price gate, writes the exception row, and refuses the export otherwise; `update-product`, `report-product-catalog`, `system/external-systems.md`, `.agents/skills/README.md`, and `scripts/README.md` follow. `scripts/check.py` enforces the product rules, with tests in scripts/tests/test_check.py and scripts/tests/test_publish_trust_center.py. The fresh-context review found no miss.

# APP-0042
## Title
Client Handling Notes: an internal-only section in client.md on how to work with the client

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
`client.md` gains an internal-only section of free-form notes on how to work with the client, each opened by the writer's role and the date with an optional source. The notes never appear in client-facing output, are never treated as a client fact, and are carried over at an account handover in `update-client-owner`'s handover brief.

Source: arcbound's APP-0183

### Problem and Trigger
`client.md` has only `# Notes`, which `formats/clients/client.md` defines as approval rules, exclusions, and anything negotiated for the client. What the team learns about how to work with a client, such as when they answer or who really approves, has no home, so it lives in people's heads and is lost when the account owner changes: `update-client-owner` step 3 writes a handover brief from the status overview, decisions, issues, contracted products, and runs, none of which hold it. Not yet seen in this repository; it affects every account owner, the incoming owner at a handover, and the Sales Representative who first meets the client.

### Desired Outcome
- `formats/clients/client.md` has a new `# Client Handling Notes` section after `# Notes`: `None`, or free-form bullets, each opening with the writer's role Display Name from `system/user-roles.md` and the date (such as `Customer Success Manager, 2026-12-18: `), never a person's name, with a source optional and kept when known.
- The format states that the notes are internal only, never used in anything the client sees, and never a client fact: anything factual learned is still written to the section or record it belongs in.
- `setup-client` writes the section as `None`, which is not a gap and opens no issue, and adds a note only from what the operator supplies.
- `update-client-owner` step 3 carries the notes into the handover brief.
- `report-client-status` may show the notes in its internal overview and leaves them out of its client export; every other skill that drafts client-facing output while reading `client.md` says never to use them.
- `scripts/check.py` checks the section's place and shape.
- Checked by running `python3 scripts/check.py` with the practice clients migrated, by adding a note to a practice client and finding it in an `update-client-owner` brief, and by running the `report-client-status` client export and finding no note in it.

### In Scope
- The `# Client Handling Notes` section, its shape, and its rules in `formats/clients/client.md`.
- The handover brief carrying the notes.
- The internal-only rule in each skill that reads `client.md` and drafts client-facing output.
- `setup-client` writing the section as `None` with no Gap issue.
- The check and its tests, and migrating the practice clients.

### Out of Scope
- Any change to `# Notes` or any other `client.md` section.
- A skill or interview that fills the notes.
- Notes on prospects or on archived client folders, which stay as they are.

### Mechanisms and Records Affected
- `formats/clients/client.md`: the section, its rules, and its checks, with a `format_version` bump from 8.
- `.agents/skills/update-client-owner/SKILL.md` (the brief), `.agents/skills/setup-client/SKILL.md`, and `.agents/skills/report-client-status/SKILL.md`; the client-facing drafts of `process-meeting-notes`, `update-client-engagement`, and `setup-order-form`; and their rows in `.agents/skills/README.md` where a summary changes.
- `clients/AGENTS.md`: one line that the notes are internal only.
- `scripts/check.py` (the `client.md` section list) and `scripts/tests/test_check.py`.
- Active documents migrated: `clients/practice-established-client/client.md` and `clients/practice-new-client/client.md`, each to the new version with the section `None`.

### Constraints
- A note never holds a person's name, a contact detail, a credential, a payment detail, an amount, a pause or exit reason the client did not state, or anything about another client.
- No note reaches a client-facing output, and a GitHub issue cites a note only in our own words.
- Contact details still appear only in `## Contact`.
- Client isolation holds, and practice folders change only through their committed migration.

### Why Held
No real clients are recorded in this repository yet. It becomes urgent before the first account handover, or once a client is onboarded whose handling the team wants to keep.

### Open Points
None

## Refined Requirement
`formats/clients/client.md` goes to version 9 with `# Client Handling Notes` after `# Notes`: `None`, or bullets each opening `<Role Display Name>, YYYY-MM-DD: ` (the writer's role from `system/user-roles.md`, Active or Retired, never a person's name) with an optional closing ` (Source: <where it was learned>)`. The notes are internal only: never used in anything the client sees, never a client fact (a fact learned still goes to the section or record it belongs in), cited in a GitHub client issue only in our own words, and never holding a person's name, a contact detail, a credential, a payment detail, an amount, a pause or exit reason the client did not state, or anything about another client. `None` is by design, not a gap, and opens no issue. `setup-client` writes `None` and adds a note only from what the operator supplies; `update-client-owner` step 3 carries the notes into the handover brief; `report-client-status` may show them in its internal overview and leaves them out of its client export; `process-meeting-notes`, `update-client-engagement`, `setup-order-form`, `update-contracted-products` (`notice` mode), and `update-client-owner` (step 5 client notice) never use them in client-facing output. `check.py` checks the section's place and shape: `None` or bullets, a known role Display Name, a valid date not after today, and no email address, credential, card or bank number, or amount. The two practice clients migrate with the section `None`; archived folders stay as they are.

## Acceptance Criteria
1. `formats/clients/client.md` is version 9 with `# Client Handling Notes` after `# Notes`: `None` or bullets opening `<Role Display Name>, YYYY-MM-DD: ` with an optional source, and rules saying the notes are internal only, never a client fact, never in client-facing output, cited in an issue only in our own words, and that `None` is not a gap.
2. `check.py` errors when the section is missing or out of place, is not `None` or bullets, a bullet does not open with a known role Display Name and a valid date not after today, or a bullet holds an email address, a credential, a card or bank number, or an amount (scripts/tests/test_check.py).
3. Both practice clients are at version 9 with the section `None`, and `check.py --all` passes.
4. `setup-client` writes the section `None` with no Gap issue and adds a note only from what the operator supplies.
5. `update-client-owner` step 3 carries the notes into the handover brief, and its client notice never uses them.
6. `report-client-status` may show the notes in its internal overview and leaves them out of the client export.
7. `process-meeting-notes`, `update-client-engagement`, `setup-order-form`, and `update-contracted-products` each say never to use the notes in client-facing output, and `clients/AGENTS.md` says the notes are internal only.
8. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
No root `AGENTS.md` or process change. `formats/clients/client.md` goes to version 9 (the section, its rules, and its checks); `clients/practice-established-client/client.md` and `clients/practice-new-client/client.md` migrate with the section `None` (no practice issue seed changes, since `None` opens no issue); `clients/AGENTS.md` gains the internal-only line. Skills follow: `setup-client` (step 2), `update-client-owner` (step 3 brief, step 5 notice, Never), `report-client-status` (overview, export, Never), and a Never line in `process-meeting-notes`, `update-client-engagement`, `setup-order-form`, and `update-contracted-products`, with their rows in `.agents/skills/README.md` where a summary changes. No skill is created or renamed, so no overlap review. `scripts/check.py` checks the section, with tests in scripts/tests/test_check.py, and `scripts/README.md` describes the check. Decided in planning: the bullet shape `<Role Display Name>, YYYY-MM-DD: <note>` with an optional closing ` (Source: ...)`, that a Retired role's Display Name is accepted, that a note's date may not be after today, and that `update-contracted-products` and `update-client-owner`'s own client notice also draft client-facing text from the client record and so carry the rule. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0042.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `formats/clients/client.md` (version 9) adds `# Client Handling Notes` after `# Notes`: `None`, or bullets `- <Role Display Name>, YYYY-MM-DD: <note>` with an optional closing source, internal only, never a client fact, needing no Gap issue when `None`, and never holding an email address, a credential, a payment number, or an amount; both practice clients are migrated. `setup-client` writes it, `update-client-owner` carries it into the handover brief and never into the client notice, `report-client-status` shows it internally and leaves it out of every export, and `process-meeting-notes`, `update-client-engagement`, `setup-order-form`, and `update-contracted-products` never use it in client-facing text; `clients/AGENTS.md`, `.agents/skills/README.md`, and `scripts/README.md` follow. `scripts/check.py` validates the notes, with tests in scripts/tests/test_check.py. The fresh-context review added tests for the remaining shape errors, a retired role, and a credential.

# APP-0043
## Title
Agent permissions and AI services from the external-systems registry

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
Each external-system record names the agent tool and command grants it needs, and `scripts/setup-scripts.py --env <vendor>` writes the target AI vendor's permission settings (for Claude, `.claude/settings.json`) as the union of the Active systems' grants, with a deny list for commands that print the environment or secrets. `check.py` flags drift between the registry and the settings, and `AGENTS.md` says a registry change updates the settings in the same change. A new `AI` Category registers every AI service that receives client material, `setup-application` registers the model provider (Claude by default), and agents send client material only to registered, Active AI services.

Source: arcbound's APP-0188, APP-0108

### Problem and Trigger
- Nothing links `system/external-systems.md` to the agent's permission settings. The repository has no `.claude/settings.json`, so every connector tool and every `gh` or script command prompts for permission, and a scheduled run, which cannot answer a prompt, stalls.
- Nothing denies the commands that would print the environment, where `WORDPRESS_SITE`, `WORDPRESS_USER`, and `WORDPRESS_APP_PASSWORD` are read by `scripts/publish-trust-center.py`.
- The registry has no category for AI services, and the model provider the agents run on is not a record in it, though `system/legal/subprocessors.md` lists Anthropic and `system/legal/ai-usage-policy.md` Section 10 requires each AI vendor and model provider to be reviewed before it processes Customer Data. Nothing stops an agent from sending client material to an AI service nobody reviewed, against the Section 8.1 commitment that no provider trains on Customer Data for others.
- Not yet seen in this repository, whose default-stack records are all `Planned`; it affects every user who runs a skill or a scheduled task, and every client whose material an agent handles.

### Desired Outcome
- Every record in `system/external-systems.md` has an `## Agent Permissions` section after `## User Connection`: vendor-neutral bullet entries (an MCP server, optionally with named tools; a shell command prefix; web fetch; web search), or `None`.
- `python3 scripts/setup-scripts.py --env claude` writes `.claude/settings.json` `permissions.allow` as the union of the `Active` records' entries in Claude syntax, keeps allow entries that are not from the registry, and writes a `permissions.deny` for commands that print the environment or a secret (such as `env`, `printenv`, `set`, and `echo $WORDPRESS_*`). A `Planned` or `Retired` record contributes nothing.
- `python3 scripts/check.py` reports an error when the settings file of the vendor `AGENTS.md` → `## Vendor` names differs from what the registry requires, holds a grant from a `Planned` or `Retired` record, or lacks the deny list.
- `AGENTS.md` says that a change to `system/external-systems.md` that adds a system, changes its Agent Permissions, or changes its Status runs `python3 scripts/setup-scripts.py --env <vendor>` and updates the vendor's settings in the same change.
- System Categories gain `AI`: a service that receives client material to generate or process it. The template ships a `claude` record (Category `AI`, Status `Planned`, Agent Permissions `None`) for the model provider, which `setup-application` confirms and activates, or replaces with the provider of the chosen vendor.
- `AGENTS.md` says agents send client material only to an AI service that is an `Active` `AI` record in `system/external-systems.md`, and `setup-application` sets an `AI` record `Active` only when the operator confirms the Section 10 review is done.
- `setup-scripts.py --env openai` or `--env gemini` says plainly that permission settings are not built for that vendor yet.
- Checked by setting one default-stack record `Active` with an entry, running `setup-scripts.py --env claude`, finding its grant and the deny list in `.claude/settings.json`, then setting it `Retired` without rerunning and seeing `check.py` report the drift.

### In Scope
- The `## Agent Permissions` section, its entry kinds and checks, and drafted entries on the default-stack records (`gmail`, `google-calendar`, `google-meet`, `google-drive`, `google-docs-esignature`, `slack`, `github`, `wordpress`), each `None` where nothing is connected in the agent environment.
- The writer in `setup-scripts.py` for Claude, the deny list, and the not-built message for OpenAI and Gemini.
- The `check.py` drift check.
- The `AGENTS.md` rules on registry changes and on AI services.
- The `AI` Category, the shipped `claude` record, and `setup-application` registering and activating the model provider.

### Out of Scope
- Per-client, tool-by-tool AI authorization.
- The OpenAI and Gemini settings writers, built when a deployment switches vendor.
- Per-user connector permissions in claude.ai or the desktop app, organization-managed settings, and `.claude/settings.local.json`.
- Bash grants beyond what a record names, including `git`.
- Any change to what an agent may do under the `AGENTS.md` Never rules and skill rules.

### Mechanisms and Records Affected
- `AGENTS.md`: the two rules, with a version bump.
- `formats/system/external-systems.md`: `## Agent Permissions`, its entry kinds and checks, and the `AI` Category, with a `format_version` bump from 5, and `system/external-systems.md` migrated (every record gains the section, plus the new `claude` record).
- `.claude/settings.json`, new, written only by the script.
- `scripts/setup-scripts.py`, `scripts/check.py`, `scripts/tests/test_check.py`, `scripts/README.md`, and `scripts/AGENTS.md`, which today say `setup-scripts.py` only manages skill symlinks.
- `.agents/skills/setup-application/SKILL.md` (steps 5 and 6: register the model provider and run the writer when a system goes `Active`), `.agents/skills/setup-my-account/SKILL.md` (the grant is repository-wide, separate from each user's own connection), and `.agents/skills/README.md`.
- `docs/build-any-ai-application.md`, where it describes `setup-scripts.py`.

### Constraints
- No credential enters a settings file or the registry, and no allow rule can read a credential.
- Exactly one vendor's settings file is written, the one `AGENTS.md` → `## Vendor` names.
- Each user still connects their own accounts through `setup-my-account`; the grant removes the prompt, not the connection.
- Connector server names are verified as the agent environment exposes them before entries are written.
- The legal documents in `system/legal/` are not changed by this item.

### Why Held
Every default-stack record is still `Planned`, so no grant would be written yet. It becomes urgent when the first system goes `Active` or a scheduled run stalls on a permission prompt.

### Open Points
None

## Refined Requirement
Every record in `system/external-systems.md` gains `## Agent Permissions` after `## User Connection`: `None`, or bullets of four vendor-neutral kinds (`MCP server: <server>`, optionally `; tools: <tool>, <tool>`; ``Command: `<prefix>` ``; `Web fetch: <host>`; `Web search`). A command prefix holds no shell metacharacter, never starts with a command that prints the environment or a file, is never a bare shell or interpreter, and never starts with a password-manager CLI; the `password-manager` record's Agent Permissions is always `None`, so no grant can read a login. `python3 scripts/setup-scripts.py --env claude` writes `.claude/settings.json` (committed): `permissions.allow` keeps every entry that is not registry-owned (registry-owned is any `mcp__`, `WebFetch`, or `WebSearch` entry and any entry a record maps to) and adds the Active records' entries in Claude syntax (`mcp__<server>`, `mcp__<server>__<tool>`, `Bash(<prefix>:*)`, `WebFetch(domain:<host>)`, `WebSearch`); `permissions.deny` holds a fixed list denying `env`, `printenv`, `set`, `export`, `declare -p`/`-x`, `/proc/self/environ`, echoing a `WORDPRESS` variable, and reading `.env` files. The writer and the drift check share one implementation in `scripts/check.py`; only the vendor `AGENTS.md` names is written, `--check` only reports, OpenAI and Gemini get a plain not-built message, and the skill symlink handling is unchanged. `check.py` reports an error when the Claude settings file is missing, lacks a required grant, holds a registry-owned grant no Active record requires, or lacks a deny entry. System Categories gain `AI`; a `Planned` `# claude` record (Category `AI`, Agent Permissions `None`) ships for the model provider, which `setup-application` confirms or replaces and sets `Active` only on the operator's word that the AI Usage Policy Section 10 review is done. Root `AGENTS.md` gains the registry-change rule in `# Every File` and the AI-service rule in `# Never`, so `formats/system/global-context.md` goes to version 6 and `formats/system/external-systems.md` to version 8. Planning settled the drafted entries, which stay on `Planned` records and so grant nothing yet: read, label, and draft tools only for `gmail` (`Gmail`), `google-drive` (`Google_Drive` and `Google_Docs`), and `slack` (`Slack`), with sending, sharing, and trashing left to prompt; `python3 scripts/client-issues.py`, `gh issue view`, and `gh issue list` for `github`; only the dry run of `scripts/publish-trust-center.py` for `wordpress`; and `None` for `google-calendar`, `google-meet`, `google-docs-esignature`, `password-manager`, and `claude`. The server names are those this agent environment exposes; other environments may name them differently, so `setup-application` confirms each server name against the environment's tool names before it sets a record `Active`. `setup-my-account` notes that the grant is repository-wide and removes the prompt, not the user's own connection. No process, client format, or practice client changes, and no new skill or mode.

## Acceptance Criteria
1. Every record in `system/external-systems.md` has `## Agent Permissions` after `## User Connection`, holding `None` or entries of the four kinds, and `check.py` rejects a malformed entry, a command prefix that could print the environment or a secret, and any entry on the `password-manager` record.
2. `python3 scripts/setup-scripts.py --env claude` writes `.claude/settings.json` with `permissions.allow` as the kept non-registry entries plus the union of the Active records' entries in Claude syntax, and `permissions.deny` holding the deny list; a Planned or Retired record contributes nothing.
3. `check.py` reports an error when `.claude/settings.json` is missing, lacks a required grant, holds a grant from a Planned or Retired record, or lacks the deny list.
4. Root `AGENTS.md` says a change to `system/external-systems.md` that adds a system, changes its Agent Permissions, or changes its Status runs `python3 scripts/setup-scripts.py --env <vendor>` and updates the vendor's settings in the same change.
5. System Categories include `AI`, and `system/external-systems.md` holds a `Planned` `# claude` record of Category `AI` with Agent Permissions `None`.
6. Root `AGENTS.md` `# Never` says client material goes only to an AI service that is an `Active` `AI` record, `formats/system/global-context.md` is version 6 and names it, and `setup-application` sets an `AI` record `Active` only on the operator's confirmation that the Section 10 review is done.
7. `setup-scripts.py --env openai` and `--env gemini` say permission settings are not built for that vendor yet.
8. A test sets a default-stack record `Active` with an entry, runs `setup-scripts.py --env claude`, finds the grant and the deny list in `.claude/settings.json`, sets the record `Retired` without rerunning, and sees `check.py` report the drift.
9. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
1. Root `AGENTS.md`: version 6, a `## Skill Invocation` sentence on permission settings, the registry-change bullet in `# Every File`, and the AI-service bullet in `# Never`. 2. No process changes. 3. `formats/system/global-context.md` to version 6 with the `# Never` description naming the AI-service rule; `formats/system/external-systems.md` to version 8 with `## Agent Permissions` in the body template, its entry kinds and rules, the `AI` Category, the `claude` record in Purpose and Rules, and the Checks. 4. `system/external-systems.md` migrated to version 8 with every record's `## Agent Permissions` and the new `# claude` record; `.claude/settings.json` written by `scripts/setup-scripts.py` run with `--env claude`; no client file or practice client changes. 5. `scripts/AGENTS.md` says `setup-scripts.py` also writes the vendor permission settings. 6. `.agents/skills/setup-application/SKILL.md` steps 5 and 6 (register and activate the model provider, confirm server names, run the writer when a system goes `Active`), Writes and Never; `.agents/skills/setup-my-account/SKILL.md` (the grant is repository-wide); the setup-application row in `.agents/skills/README.md`. 7. `system/README.md` and `docs/build-any-ai-application.md` where they describe the registry and `setup-scripts.py`. 8. `scripts/check.py` (the section, the `AI` category, the entry lint, the mapping, the deny list, and the drift check), `scripts/setup-scripts.py` (the writer, `--check`, and the not-built message), `scripts/README.md`, and scripts/tests/test_check.py (the fixture section, the test copy including the settings file, and new tests).

Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0043.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. Every record in `system/external-systems.md` has an `## Agent Permissions` section of vendor-neutral entries (MCP server with optional tools, command prefix, web fetch, web search) or None, and the new `AI` Category registers AI services, with a Planned `claude` record for the model provider (`formats/system/external-systems.md` version 8). `scripts/setup-scripts.py` writes `.claude/settings.json` for the vendor root `AGENTS.md` names: the union of the Active records' grants plus a fixed deny list for commands that print the environment or a WordPress secret and for .env files; OpenAI and Gemini report that settings are not built yet. `scripts/check.py` checks the entries (no shell metacharacters, environment printers, password-manager tools or bare shells; the password-manager record must be None) and reports drift between the registry and the settings. Root `AGENTS.md` (version 6, with the global-context format at 6) requires a registry change to rerun the writer in the same change and allows client material only to an Active AI record set Active after the Section 10 review. setup-application, setup-my-account, the READMEs, scripts/AGENTS.md and the build guide follow; tests in scripts/tests/test_check.py. Every record stays Planned, so the allow list is empty today. The fresh-context review found no misses; it flagged that a future record could still name an interpreter with arguments (such as python3 -c), which the entry check does not yet refuse.

# APP-0044
## Title
Several roles per user in priority order, and an optional per-client team in client.md

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
A user may hold several roles in priority order, the first being their primary role, which `train-me`, `list-my-skills`, `find-next-steps`, and reporting use. Optionally, each client's `client.md` names one person per role on that account.

Source: arcbound's APP-0193

### Problem and Trigger
- `system/users.md` gives each user exactly one `## Primary Role`, so a person who does two roles' work, common in a small organization, can be recorded in only one. Stages, skills, User Setup steps, and scheduled duties owned by their other role never reach them.
- A client's staffing is known only indirectly: `client.md` → `## Owner Role` names the owning role, and the account owner is derived from users' `## Assigned Clients`. Nothing records who serves the client in each other role, and once a user can hold several roles, two users assigned to one client could both hold its Owner Role with nothing to say which owns it.
- Not yet seen in this repository, which records no users; it affects every user and the account owner of every client.

### Desired Outcome
- `system/users.md` replaces `## Primary Role` with `## Roles`: a bullet list of role headings in priority order, at least one, without repeats. The first is the user's primary role.
- `train-me` and `list-my-skills` lead with the primary role and also cover the user's other roles; `find-next-steps` offers stages owned by any role the user holds, the primary role's first; `setup-my-account` walks the User Setup steps and schedules the duties of every role the user holds; reporting that names one role per user (the backlog owner's role label in `scripts/sync-github.py`) uses the primary role.
- The order never decides who owns a stage or a client issue.
- `client.md` gains `## Team` after `## Owner Role`: `None`, or a table `| Role | User |` with at most one row per role, each User an `Active` user in `system/users.md` (by email heading) who holds that role and whose `## Assigned Clients` names this client.
- The team record complements, and does not replace, `## Assigned Clients` and `## Owner Role`, as the least disruptive choice: `## Assigned Clients` stays the one source of client access, `## Owner Role` stays the owning role and the default owning role of client issues, and `scripts/client-issues.py` is unchanged. When `## Team` has a row for the Owner Role, that user is the account owner; otherwise the owner is derived as today, from the one `Active` assigned user who holds the Owner Role in any position. Two or more such users with no Team row is an error.
- Checked by recording a user with two roles and seeing `list-my-skills` show both with the primary first, and by assigning two users who both hold a client's Owner Role and seeing `check.py` report an error until `## Team` names one of them.

### In Scope
- `## Roles` in `system/users.md` and every reader of `## Primary Role`.
- The optional `## Team` section in `client.md`, its checks, and the account-owner derivation that reads it.
- Writing Team rows: `setup-client` asks for them (none is allowed), `setup-user` offers them when it assigns a client, `update-client-owner` updates the Owner Role row on a handover, and `remove-user` removes the user's rows when it clears their assigned clients.
- Relaxing the `client.md` rule that no staff member is named in the client folder, for `## Team` only, which names users by their `system/users.md` email heading and nothing else.

### Out of Scope
- Any new role or any change to the roles in `system/user-roles.md`.
- Moving client access from `## Assigned Clients` to `client.md`, and removing `## Owner Role`.
- Requiring a Team row for any role.
- Capacity or load reporting by role.
- Recording a Team change as a decision row.

### Mechanisms and Records Affected
- `formats/system/users.md`: `## Primary Role` becomes `## Roles`, with a `format_version` bump from 3; `system/users.md` holds no users, so only its header moves to the new version, and each future migration turns a Primary Role into a one-bullet `## Roles`.
- `formats/clients/client.md`: `## Team` and the owner derivation, with a `format_version` bump from 8; the practice clients' `client.md` (`clients/practice-established-client/`, `clients/practice-new-client/`) migrated to the new version with `## Team` `None`, since practice clients are never assigned.
- `formats/system/user-roles.md`, `formats/system/process.md`, `process/README.md`, `process/management.md`, and `formats/system/external-systems.md`, where they say "primary role".
- `clients/AGENTS.md`, `clients/README.md`, and `system/README.md`.
- Skills: `setup-user`, `remove-user`, `train-me`, `list-my-skills`, `find-next-steps`, `setup-my-account`, `setup-client`, `update-client-owner`, and `.agents/skills/README.md`.
- `scripts/check.py` (user fields, role checks, the owner derivation, the Booking Links warning, the Team checks), `scripts/sync-github.py`, `scripts/tests/test_check.py`, and `scripts/README.md`.
- `docs/build-any-ai-application.md`, where it describes users and roles.

### Constraints
- `## Assigned Clients` remains routing metadata only, and a user reaches only the clients it names.
- Client isolation holds: `## Team` names only users, never another client, and `check.py` reads only this client's slug in users' Assigned Clients.
- A practice client's `## Team` is always `None`.
- No user, role, or decision row is deleted; a retired user is removed from Team rows, not from `system/users.md`.

### Why Held
No users are recorded in this repository yet. It becomes urgent when the first person must hold two roles.

### Open Points
None

## Refined Requirement
- `system/users.md` replaces `## Primary Role` with `## Roles`: a bullet list of role headings in priority order, at least one, no repeats; the first is the primary role. An `Active` user holds only `Active` roles; a `Retired` user keeps its list. `formats/system/users` goes to version 4.
- A user holds a role when it is anywhere in `## Roles`. Stage offers, User Setup steps, scheduled duties, the skills listed, the System Administrator test in `train-me` and `report-client-status` all mode, and account ownership use every held role. Only reporting that names one role per user (the backlog owner's `role:` label in `scripts/sync-github.py`) and the order of presentation use the primary role. The order never decides who owns a stage or a client issue.
- `client.md` gains `## Team` after `## Owner Role`: `None`, or a table `| Role | User |` with at most one row per role, each Role an `Active` role and each User an `Active` user who holds that role and whose `## Assigned Clients` names the client. A practice client's Team is always `None`. `formats/clients/client` goes to version 11 and the three practice clients migrate with `## Team` `None`.
- The account owner is the Team row's user for the Owner Role when there is one, otherwise the one `Active` assigned user who holds the Owner Role in any position; two or more with no Team row is an error, none a warning. `## Assigned Clients` and `## Owner Role` keep their roles; `scripts/client-issues.py` is unchanged.
- `setup-client`, `setup-user`, `update-client-owner`, and `remove-user` write Team rows; a Team change writes no decision row.
- Settled in planning: every role an `Active` user lists must be `Active`; a Team row naming a `Retired` user, a user without that role, or an unassigned user is an error; `system/user-roles` (4), `system/process` (10), and `system/external-systems` (7) bump for their "primary role" rules, and `process/management.md` goes to version 4.

## Acceptance Criteria
1. `formats/system/users.md` is version 4 with `## Roles`, and `check.py` errors on a missing or empty list, a repeat, an unknown role, and a non-`Active` role on an `Active` user.
2. No reader of `## Primary Role` remains in skills, scripts, formats, process files, subtree docs, or the build guide.
3. `list-my-skills`, `train-me`, `find-next-steps`, and `setup-my-account` cover every role a user holds, the primary role first, and `report-client-status` all mode and `train-me` test whether the user holds the `system-administrator` role.
4. `scripts/sync-github.py` labels a backlog item with its owner's first role, covered by a test of a two-role user.
5. `formats/clients/client.md` is version 11 with `## Team` after `## Owner Role`, the practice clients are migrated with `## Team` `None`, and `check.py` errors on a malformed Team, a repeated role, a non-`Active` role, a user who is not an `Active` assigned user holding the role, and a non-`None` Team on a practice client.
6. A user whose second role is the Owner Role owns the client, and two assigned users holding the Owner Role is an error until `## Team` names one of them (tests in scripts/tests/test_check.py).
7. `setup-client`, `setup-user`, `update-client-owner`, and `remove-user` write Team rows as the request describes, with no decision row.
8. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
1. Process: `process/management.md` (version 4, reminders for each user who holds a stage-owning role) and `process/README.md`.
2. Formats: `formats/system/users.md` (4), `formats/clients/client.md` (11), `formats/system/user-roles.md` (4), `formats/system/process.md` (10), `formats/system/external-systems.md` (7).
3. Data: headers of `system/users.md`, `system/user-roles.md`, and `system/external-systems.md`; the three practice clients' client.md files with `## Team` `None`.
4. Docs: `clients/AGENTS.md`, `clients/README.md`, `system/README.md`, `docs/build-any-ai-application.md`.
5. Skills: `setup-user`, `remove-user`, `train-me`, `list-my-skills`, `find-next-steps`, `setup-my-account`, `setup-client`, `update-client-owner`, `report-client-status`, and `.agents/skills/README.md`.
6. Scripts: `scripts/check.py` (user roles, booking-link warning, `## Team` checks, owner derivation), `scripts/sync-github.py`, scripts/tests/test_check.py (check and sync tests), and `scripts/README.md`.

Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0044.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. A user record now holds `## Roles`, a bulleted list in priority order with the primary role first, in place of `## Primary Role` (`formats/system/users.md` version 4, with a migration note). `client.md` gains an optional `## Team` table of role and user for the client (`formats/clients/client.md` version 11); `## Assigned Clients` stays the only source of access. `scripts/check.py` reads every role a user holds, checks Team rows (Active role, Active user assigned to the client), and `scripts/sync-github.py` labels by the first role. `process/management.md` (version 4), the formats that name a user's role, the practice clients, the docs, and the skills that read a user's role (setup-user, remove-user, update-client-owner, setup-client, list-my-skills, train-me, find-next-steps, setup-my-account, report-client-status, setup-order-form) follow. scripts/client-issues.py is unchanged. The fresh-context review fixed the client.md format's Validation version, added the users format migration note, and added three tests for a missing Roles section, a wrong Team header, and a Team row naming a Retired role.

# APP-0045
## Title
Client risk signals as a Risk issue kind, and an all-clients view in report-client-status

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
Warning signs that a client may leave are logged as a new Client Issue Kind, `Risk`, each carrying one signal from a fixed list (Silence, Missed Meeting, Cost Remark, Contract or Export Request, Staffing Change, Other), written in our own words, and closed when the account owner has dealt with it. `report-client-status` gains an all-clients mode: one line per client, built only from that client's own folder and issues and never ranked or compared, plus counts taken from records that already exist. Health scores, thresholds, and a lifecycle-stage field are left out.

Source: arcbound's APP-0107, APP-0113, APP-0180

### Problem and Trigger
A warning sign (a client going quiet, a missed meeting, a remark about cost, a request for the contract or an export of their data, a change of people on their side) has nowhere to go: the Client Issue Kinds in `formats/system/work-layer.md` are only `Gap`, `Client Issue` (a material issue the client raised), and `Client Ask`, so a sign the client never raised as an issue is lost or left to memory. `report-client-status` shows one client at a time, so no one can see every account at once without running it once per client. Not yet seen in this repository, which has no real clients; it affects account owners and whoever looks after the whole book of clients.

### Desired Outcome
- `Risk` is a fourth Client Issue Kind with label `kind:risk`. Each Risk carries exactly one Signal from a fixed Risk Signals list: `Silence`, `Missed Meeting`, `Cost Remark`, `Contract or Export Request`, `Staffing Change`, `Other`. Like a Gap or a Client Issue it has no Due and no Default, its body is in our own words and never quotes the client, and it closes with a Resolution comment once the account owner has dealt with it.
- `scripts/client-issues.py` opens, lists, updates, and closes a Risk: `open` takes `--signal`, required on a Risk and refused on any other kind, and writes it as a `Signal:` body line; `list --kind Risk` filters to Risks.
- `review-open-issues` `log` mode can propose a Risk with its Signal, and `review` mode walks open Risks like any other open issue.
- `report-client-status` single-client mode lists the client's open Risks with their Signals in their own part of the internal overview, and never in the client-facing export.
- `report-client-status` gains an all-clients mode. For each client folder under `clients/` other than practice clients, read in its own pass, it writes one line: the client's name, account owner, Engagement Status, runs in flight, open issues and open asks with overdue asks flagged, contracted lines inside a renewal or notice window, and open Risks with their Signals. Lines are listed in a fixed order that carries no judgement (by client name), never ranked, scored, sorted by any measure, or compared.
- Below the lines, counts derived from existing records only: clients by Engagement Status (`Active`, `Paused`), total runs in flight, and archived client folders under `archive/`.
- The view goes to a private Claude artifact or to `tmp/report-client-status-all.md`; no governed file is written.
- Checked by opening a Risk with each Signal on a practice client through `client-issues.py` and seeing a Risk without `--signal`, and a Gap with one, refused; then running the all-clients mode over two test clients and finding each line built only from its own folder and issues, in name order, with the counts matching the folders, and no governed file changed.

### In Scope
- The `Risk` kind and the Risk Signals vocabulary in the work-layer format and record.
- `--signal` and the `Signal:` body line in `client-issues.py`, and its tests.
- Logging and reviewing a Risk in `review-open-issues`.
- Open Risks in the single-client overview of `report-client-status`.
- The all-clients mode of `report-client-status`, its per-client line, its counts, and its output.

### Out of Scope
- Health scores, Green/Yellow/Red ratings, signal thresholds, and any automatic opening of a Risk (for example from days without a reply).
- A lifecycle-stage field on `client.md`, and any stored snapshot of counts.
- A recurring management process or `system/management-checklist.md` row for the all-clients view.
- Prices, amounts, or revenue in either mode.
- Any change to the client-facing export, which never shows a Risk.

### Mechanisms and Records Affected
- `formats/system/work-layer.md`: `Risk` in Client Issue Kinds, the Risk Signals vocabulary, and the `Signal:` body line in the Client Issue Shape, with a `format_version` bump (4 to 5), and `system/work-layer.md` migrated to the new version with the `kind:risk` label in its Client Issue Shape.
- `scripts/client-issues.py` (`KINDS`, `BODY_FIELDS`, `--signal` on `open`), `scripts/tests/test_check.py`, and `scripts/README.md`.
- `scripts/check.py` checks the work-layer record's `format_version`; it does not check the issue kinds today and needs no new kind check.
- `.agents/skills/review-open-issues/SKILL.md` and `.agents/skills/report-client-status/SKILL.md`, and their rows in `.agents/skills/README.md`.
- No client format changes shape, so no practice-client file migrates; the practice issue store in `scripts/practice-issues/` needs no change.

### Constraints
- Client isolation, per the root `AGENTS.md` rule that no client folder references, copies from, or compares against another, and `clients/AGENTS.md`: the all-clients view stays within it because each line is built in its own pass from only `clients/<slug>/` and `client-issues.py list --client <slug>` and `remind --client <slug>`; no value from one client is read into or set beside another's line as a comparison; the lines are never ranked, scored, or ordered by any measure; the only figures across clients are counts of existing records (Engagement Status, runs in flight, archived folders) that state no client fact; and the view writes nothing to `system/` or to any client folder.
- A Risk never holds the text of a client's message, a contact detail, a credential, or an amount (the work-layer Content Rules).
- `report-client-status` stays read-only in both modes and never runs `client-issues.py open`, `update`, or `close`.
- A Risk never appears in a client-facing export.
- Practice clients are never included in the all-clients view.

### Why Held
No real clients are served through this repository yet, so there is no book of accounts to watch. It becomes urgent when the first few clients are onboarded.

### Open Points
None

## Refined Requirement
Risk becomes a fourth Client Issue Kind (`kind:risk`) with a fixed Risk Signals vocabulary (`Silence`, `Missed Meeting`, `Cost Remark`, `Contract or Export Request`, `Staffing Change`, `Other`). A Risk carries exactly one Signal as a `Signal:` body line, no Due and no Default, is written in our own words (never the client's text, a contact detail, a credential, or an amount), shows `Open` in the Client Issues project, and closes with a Resolution comment once the account owner has dealt with it. `client-issues.py` takes `--signal` on `open` (required on a Risk, refused on any other kind) and on `update` (a Risk only), filters with `list --kind Risk`, and shows a `Signal` column in `list`; the Signal lives only in the issue body, with no new project field. `review-open-issues` logs and reviews Risks, and `process-meeting-notes` routes a warning sign from a call to `log` as a Risk. `report-client-status` adds an internal Risk signals part to its single-client overview, never in the client export, and gains an `all` mode: one line per client in name order, each built in its own pass from only that client's folder and its own `client-issues.py list` and `remind` output, never ranked, scored, or compared, with counts from existing records only, written to tmp/report-client-status-all.md or a private Claude artifact the skill never shares, and no governed file written. Planning settled that the view covers the clients the user may serve: every non-practice client folder and the archived count for a System Administrator, otherwise only the clients in the user's own `## Assigned Clients`.

## Acceptance Criteria
1. `formats/system/work-layer.md` is version 5 with `Risk` (`kind:risk`), the Risk Signals vocabulary, and the `Signal:` body line, and `system/work-layer.md` is migrated to `format_version: 5`.
2. `client-issues.py open --kind Risk --signal <Signal>` opens a Risk with a `Signal:` body line and the `kind:risk` label for each of the six Signals; a Risk without `--signal`, an unknown Signal, a Gap with `--signal`, and a Risk with `--due` are refused.
3. `client-issues.py list --kind Risk` lists only Risks with their Signal, `update --signal` changes a Risk's Signal and is refused on any other kind, and `close` closes a Risk with its Resolution comment.
4. `review-open-issues` `log` proposes and opens a Risk with its Signal, and `review` walks open Risks like any other open issue.
5. `report-client-status` single-client mode lists open Risks with their Signals in the internal overview, and the client-facing export leaves every Risk out.
6. `report-client-status` `all` mode writes one line per covered client, in name order, each built only from its own folder and issues, with counts from existing records, no practice client, no amount, written only to tmp/report-client-status-all.md or a private artifact, and no governed file changed.
7. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass, with tests in scripts/tests/test_check.py covering criteria 2 and 3.

## Plan
1. `formats/system/work-layer.md` to version 5: the `Risk` kind, the Risk Signals vocabulary, the `Signal:` line and `kind:risk` in the Client Issue Shape, rules that a Signal is only and always on a Risk and that a Risk holds no amount, and the all-clients view built one client per pass. 2. `system/work-layer.md` migrated to `format_version: 5`. No client format changes, so no practice-client file or practice issue seed migrates; `scripts/check.py` reads the version from the format title and needs no change. 3. `clients/AGENTS.md` names the Risk kind and the all-clients mode. 4. `.agents/skills/review-open-issues/SKILL.md`, `.agents/skills/report-client-status/SKILL.md` (the `all` mode; overlap and conformance review: no other skill reports across clients, a mode rather than a new skill, Conforms as a shipped procedure carrying its own stage rules), `.agents/skills/process-meeting-notes/SKILL.md`, and their rows in `.agents/skills/README.md`. 5. `docs/build-any-ai-application.md` where it lists the kinds and describes `report-client-status`. 6. `scripts/client-issues.py` (`KINDS`, `RISK_SIGNALS`, `BODY_FIELDS`, `--signal` on `open` and `update`, the `Signal` column in `list`), `scripts/README.md`, and tests in scripts/tests/test_check.py.

Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0045.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `formats/system/work-layer.md` moves to version 5 with a fourth Client Issue Kind, `Risk` (`kind:risk`), a Risk Signals vocabulary (Silence, Missed Meeting, Cost Remark, Contract or Export Request, Staffing Change, Other) carried as a `Signal:` body line, and rules that a Risk holds no amount or client quote, is never scored or opened automatically, and never reaches a client; `system/work-layer.md` is migrated. `scripts/client-issues.py` takes `--signal` on `open` and `update` for a Risk only and lists a Signal column. `review-open-issues` logs and reviews Risks, `process-meeting-notes` routes a warning sign from a call to it, and `report-client-status` gains an `all` mode: one line per client, each built in its own pass from that client's folder and issues, in name order, never ranked or compared, with counts from existing records, written to tmp/ or a private artifact; a system administrator sees every client, anyone else only their assigned clients. `clients/AGENTS.md`, `.agents/skills/README.md`, `scripts/README.md`, and `docs/build-any-ai-application.md` follow; tests in scripts/tests/test_check.py. The fresh-context review added how `review` corrects a Signal and three refusal tests.

# APP-0046
## Title
Fresh-context review of a product's published sections before they are saved

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
When `update-product` adds a product or changes any of its client-facing published sections (Description, Deliverables, Client Responsibilities, Service Limits, Exclusions), a fresh-context subagent reviews those sections before they are written, for clarity, use of the agreement's defined terms by name, measurable deliverables, and consistency with related products. The operator accepts or rejects each suggestion. Hours allocation and market-price research are left out.

Source: arcbound's APP-0138

### Problem and Trigger
A product's Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are the public product terms that `update-legal-documents` `publish` mode puts on the Trust Center at `/trust/products/<slug>/`, but `update-product` writes them straight from the operator's interview answers with no independent read. Vague wording, a deliverable that cannot be measured, a term the Master Subscription Agreement defines used under another name, or a clash with a neighbouring product goes out to clients as written. Not yet seen in this repository, which records no products; it affects the System Administrator who runs `update-product` and the clients who read the terms.

### Desired Outcome
- On an add, and on an edit that changes any of the five published sections, `update-product` gives a fresh-context subagent only those sections as drafted, the defined terms in `system/legal/master-subscription-agreement.md` (`## 1. Definitions`), and the published sections of the other products in `system/products/`.
- The subagent returns suggestions, each naming the section, the text, the reason (clarity, a defined term not used by name, a deliverable that cannot be measured, or an inconsistency with a named product), and a proposed rewrite.
- The operator accepts or rejects each suggestion one by one; accepted rewrites are applied before the playback, and nothing is written before the review is finished.
- An edit that changes none of the five sections, and a retirement, skip the review.
- Checked by adding a test product whose Deliverables include an unmeasurable item and a synonym for a defined term, seeing both suggested, accepting one and rejecting the other, and finding only the accepted rewrite in the written file; and by editing only an internal field and seeing no review.

### In Scope
- The review step in `update-product`'s add and edit procedure, between the interview and the playback.
- What the subagent is given and what each suggestion carries.
- The operator's accept-or-reject decision per suggestion.

### Out of Scope
- Hours allocation or any role-hours model.
- Market-price research, web research, and any change to the price, price options, price floor, or other unpublished fields.
- Re-reviewing existing products until they are next added or their published sections edited.
- Any change to `update-legal-documents` or the Trust Center publisher.
- A stored record of review findings.

### Mechanisms and Records Affected
- `.agents/skills/update-product/SKILL.md` (Reads, Procedure, Never) and its row in `.agents/skills/README.md`.
- No format changes; `formats/system/product.md` and `system/products/` keep their shape, so no record or practice client migrates.
- Related, not a dependency: APP-0037 also changes `update-product`, so the two will be planned alongside each other.

### Constraints
- The subagent proposes and the operator decides; no suggestion is applied without the operator's acceptance.
- The review never adds a deliverable, limit, exclusion, or fact the operator did not state; a rewrite only rewords or flags.
- The published sections stay free of prices and internal text, and the catalog holds no client fact.
- The subagent reads only the product, the agreement's definitions, and the other products' published sections, never a client folder.

### Why Held
No products are recorded in this repository yet. It becomes urgent when the first product is added or its published terms are about to be released to the Trust Center.

### Open Points
None

## Refined Requirement
- On an add, and on an edit that changes any of the five published sections (Description, Deliverables, Client Responsibilities, Service Limits, Exclusions), `update-product` runs a published-terms review after the interview, the price gate, and the edit and retirement warnings, and before the playback.
- The reviewer is a fresh-context subagent given only all five sections as drafted (all five even when an edit changed one, so it can judge consistency within the product), the defined terms under `## 1. Definitions` of `system/legal/master-subscription-agreement.md`, and the five published sections of every other product in `system/products/`. Retired products, prices, unpublished fields, and client folders are never given.
- Each suggestion names the section, quotes the text, gives one reason (Clarity, Defined term not used by name, Deliverable not measurable, or Inconsistent with a named product), and proposes a rewrite that only rewords. Where a fix would need a fact the operator did not state, the suggestion flags the gap and asks the operator instead of proposing invented text.
- The operator accepts or rejects each suggestion one at a time; accepted rewrites replace the drafted text before the playback, rejected ones leave it unchanged, and nothing is written before the review is finished.
- An edit that changes none of the five sections, and a retirement, skip the review. If no subagent can be started, the agent runs the review itself from only those inputs and says so.
- No findings record, no format change, and existing products are reviewed only when next added or their published sections edited. APP-0037's Default Discounts interview and Included or priced boundary are unchanged.

## Acceptance Criteria
1. `update-product`'s Procedure runs the review on an add and on an edit that changes any of the five published sections, after the interview checks and before the playback.
2. The skill states that the reviewer gets only the five drafted sections, the Master Subscription Agreement's `## 1. Definitions` terms, and the other catalog products' published sections, and never a client folder or an unpublished field.
3. Each suggestion carries the section, the text, one reason from the fixed set, and a proposed rewrite, or a flagged gap with a question in place of an invented fact.
4. The operator accepts or rejects each suggestion one at a time; only accepted rewrites appear in the playback and the written file, and nothing is written before the review finishes.
5. An edit that changes none of the five sections, and a retirement, skip the review.
6. No format, record, or script rule changes, and APP-0037's Default Discounts and Included or priced text in `update-product` are intact.
7. The `update-product` row in `.agents/skills/README.md` reflects the review, and `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
1. No change to `AGENTS.md`, `process/`, `formats/`, active data, or subtree `AGENTS.md`: the product format keeps its shape, so no record or practice client migrates.
2. `.agents/skills/update-product/SKILL.md`: add a **Published-terms review** boundary, add the agreement's definitions to Reads, insert Procedure step 5 "Review the published sections" before the playback (playback, write, and verify renumber to 6, 7, 8), and add Never bullets against applying an unaccepted suggestion and against giving the reviewer a client folder or unpublished field.
3. `.agents/skills/README.md`: update the `update-product` row's purpose and reads.
4. No script change; rerun the skill setup script so the skill links stay current.
5. Overlap and conformance review: no other skill or mode reviews product terms (`update-legal-documents` publishes them, `report-product-catalog` renders them); the name and group are unchanged; verdict Conforms, a shipped procedure carrying its own stage rules.

Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0046.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `update-product` gains step 5, Review the published sections: on an add, or an edit that changes any of Description, Deliverables, Client Responsibilities, Service Limits, or Exclusions, a fresh-context subagent given only those five drafted sections, the defined terms in `## 1. Definitions` of the Master Subscription Agreement, and the published sections of the other products in `system/products/` returns suggestions, each with its section, the quoted text, a reason (Clarity, Defined term not used by name, Deliverable not measurable, or Inconsistent with another named product), and a rewording, asking a question where a fix would need a fact the operator never gave; the operator accepts or rejects each before the playback, and nothing is written until every suggestion is decided. The reviewer never sees a client folder, a price, or an unpublished field. `.agents/skills/README.md` follows. The fresh-context review found no miss.

# APP-0047
## Title
Where shared logins and third-party personal data live: the password manager and the client's own Drive folder

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
Shared and client logins live only in the organization's password manager, registered as an external system whose vendor the operator chooses in `setup-application` from a placeholder record the template ships; a login is never sent by email, Slack, or chat. Each user's `setup-my-account` confirms, on the person's word, that they keep their work logins in a password manager with two-step login on. Personal data about anyone other than the client's primary contact in `client.md` (the client's own customers, leads, or attendees) never enters the repository, a commit, a GitHub issue, or Slack; it lives only in the client's own Drive folder, in a folder the `google-drive` record's layout names, and working copies in `tmp/` are deleted when the run ends. Both are root `AGENTS.md` → `# Never` rules.

Source: arcbound's APP-0146, APP-0158

### Problem and Trigger
- Root `AGENTS.md` → `# Never` forbids storing credentials anywhere in the repository, but nothing says where a shared or client login does live, so it can end up in an email, a Slack message, or a chat. `system/external-systems.md` has no record for a password manager, and no `## User Setup` step asks a person to keep their own work logins in one or to turn on two-step login.
- The repository holds one client contact by design (`formats/clients/client.md` → `## Contact`), and GitHub client issues already forbid a personal contact detail. Nothing says where the personal data of other people a client's work involves (the client's own customers, leads, or event attendees) belongs, or that a working copy in `tmp/` must not outlive the run. The `google-drive` layout names only `Reports/`, `Presentations/`, and `Order Forms/`.
- Not yet seen in this repository; it affects every user, the System Administrator who sets up shared systems, and every client whose work touches third-party personal data.

### Desired Outcome
- Root `AGENTS.md` → `# Never` states that a shared or client login lives only in the organization's password manager and is never sent by email, Slack, or chat; and that personal data about anyone other than the client's primary contact in `client.md` never enters the repository, a commit, a GitHub issue, or Slack, lives only in the named folder of the client's own Drive folder, and that a working copy in `tmp/` is deleted when the run ends.
- `system/external-systems.md` ships a `Planned` `# password-manager` record (Category `Identity`) whose Display Name and administration the operator completes in `setup-application` once they choose the vendor. Its Coordination Guidance says shared and client logins live only there, kept per client and never shared across clients, never sent by email, Slack, or chat, and that the agent never reads or handles a login.
- That record's `## User Setup` holds one `All` row: keep every login used for the work in a password manager, with two-step login on, checked on the person's word. `setup-my-account` walks it like any `All` row once the record is `Active`.
- The `google-drive` record's client folder layout names the one subfolder of the client's own folder that holds third-party personal data.
- `setup-application` step 5 lists the password-manager record among the default records the operator confirms or retires, and asks for the vendor.
- Checked by reading `AGENTS.md` → `# Never` and the two `system/external-systems.md` records, by running `setup-my-account` for a user once the record is `Active` and finding the password-manager step, and by `python3 scripts/check.py` passing.

### In Scope
- The two `# Never` rules in root `AGENTS.md`.
- The `password-manager` placeholder record, its Coordination Guidance, and its `All` User Setup row.
- The third-party personal-data subfolder in the `google-drive` layout.
- `setup-application` naming the record in its default stack and asking for the vendor.
- Every place that lists the default stack.

### Out of Scope
- Any agent access to the password manager: no connector, CLI, or secrets automation.
- Choosing or buying a vendor; the operator does that in `setup-application`.
- What a person keeps in their own personal password manager beyond the User Setup step.
- The file layout inside the personal-data subfolder.
- Personal data that stays in the external system it arrived in (a mailbox, a calendar invite, a meeting transcript), which the repository links to and never copies.
- How client logins are gathered from a client.

### Mechanisms and Records Affected
- Root `AGENTS.md` → `# Never`, and `formats/system/global-context.md` → `# Never` description naming both rules, with a version bump and the root file's first line following.
- `system/external-systems.md`: the new `password-manager` record and the `google-drive` layout; `formats/system/external-systems.md` → Purpose and Rules naming the record in the default stack, with a `format_version` bump and the header of `system/external-systems.md` following.
- `.agents/skills/setup-application/SKILL.md` step 5 and its row in `.agents/skills/README.md`.
- `.agents/skills/setup-my-account/SKILL.md`: no procedure change expected; the step reaches it as an `All` User Setup row.
- `system/README.md` and `docs/build-any-ai-application.md`, where they list the default stack.
- `scripts/tests/test_check.py` only where it builds the default stack.
- No client format changes shape, and no practice client migrates.

### Constraints
- The agent never reads, copies, or handles a credential, and no record names a login, a vault secret, or a credential-like value (`scripts/check.py` rejects `password:`, `token:`, and the like in external-system guidance).
- Client isolation holds: logins and personal data are kept per client, never shared across clients.
- The client's primary contact stays in `client.md` → `## Contact`, the one place contact details appear.
- A Drive file is linked from the repository, never copied into it.

### Why Held
No client logins or third-party personal data are handled through this repository yet. It becomes urgent when the first client's work needs a shared login or a list of the client's customers, leads, or attendees.

### Open Points
None

## Refined Requirement
Shared and client logins live only in the organization's password manager, a `Planned` `# password-manager` record (Category `Identity`) in `system/external-systems.md` whose placeholder Display Name `setup-application` step 5 replaces with the vendor the operator names; its Data Mapping, System Administration, User Connection, and Owner ship `None`, its Coordination Guidance says logins live only there, kept per client and never shared across clients, never sent by email, Slack, or chat, and that the agent never reads or handles a login, and its one `All` User Setup row asks each person to keep every work login in a password manager with two-step login on, checked on the person's word, which `setup-my-account` walks unchanged once the record is `Active`. Personal data about anyone other than the client's primary contact in `client.md` never enters the repository, a commit, a GitHub issue, or Slack; it lives only in the client's own Drive folder under `Personal Data/`, and a working copy in `tmp/` is deleted when the run ends. Both are root `AGENTS.md` `# Never` rules. Planning settled the subfolder name `Personal Data/`, beside `Reports/`, `Presentations/`, and `Order Forms/`, with no month subfolders, and a `google-drive` guidance bullet saying what it holds and that the repository links to it and never copies it. `formats/system/global-context.md` goes to version 4 and `formats/system/external-systems.md` to version 6 (Purpose and Rules only, no section, column, or vocabulary change), so `scripts/check.py` needs no new logic and only `system/external-systems.md` and the root `AGENTS.md` first line follow. The `setup-application` change only extends the default records it walks and asks for an existing record's Display Name, adding no mode, stage, or written record, so no overlap review is needed. No client format or practice client changes.

## Acceptance Criteria
1. Root `AGENTS.md` `# Never` holds a rule that a shared or client login lives only in the organization's password manager and is never sent by email, Slack, or chat.
2. Root `AGENTS.md` `# Never` holds a rule that personal data about anyone other than the client's primary contact in `client.md` never enters the repository, a commit, a GitHub issue, or Slack, lives only in the client's own Drive folder under `Personal Data/`, and that a working copy in `tmp/` is deleted when the run ends.
3. `formats/system/global-context.md` is version 4, its `# Never` description names both rules, and the root `AGENTS.md` first line says version 4.
4. `system/external-systems.md` holds a `Planned` `# password-manager` record, Category `Identity`, whose Coordination Guidance says shared and client logins live only there, kept per client and never shared across clients, never sent by email, Slack, or chat, and that the agent never reads or handles a login; its User Setup holds one `All` row checked on the person's word.
5. The `google-drive` record's client folder layout names `Personal Data/` as the one subfolder for third-party personal data.
6. `formats/system/external-systems.md` is version 6 and names the password manager in the default stack, and `system/external-systems.md` is migrated to `format_version: 6`.
7. `setup-application` step 5 lists `password-manager` among the default records and asks for the vendor, and its row in `.agents/skills/README.md`, `system/README.md`, and `docs/build-any-ai-application.md` list the password manager in the default stack.
8. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass.

## Plan
1. Root `AGENTS.md`: first line version 4 and the two `# Never` rules. 2. No process changes. 3. `formats/system/global-context.md` to version 4, its `# Never` description naming both rules; `formats/system/external-systems.md` to version 6, Purpose naming the password manager in the default stack and one Rules bullet on the placeholder record. 4. `system/external-systems.md` migrated to `format_version: 6`, the new `# password-manager` record after `github`, and the `google-drive` layout naming the Personal Data subfolder with its guidance bullet; no client file or practice client changes. 5. No subtree `AGENTS.md` changes. 6. `.agents/skills/setup-application/SKILL.md` step 5 and its row in `.agents/skills/README.md`; `setup-my-account` unchanged. 7. `system/README.md` and `docs/build-any-ai-application.md` where they list the default stack, and the latter's summary of `# Never`. 8. No script change: `scripts/check.py` reads both versions from the format titles, and scripts/tests/test_check.py builds external systems with `fmt_version`.

Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0047.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. Root `AGENTS.md` (version 4, with `formats/system/global-context.md` version 4) gains two Never rules: shared and client logins live only in the organization's password manager and are never sent by email, Slack, or chat; and personal data about anyone other than the client's primary contact never enters the repository, a commit, a GitHub issue, or Slack, lives only in the client's own Drive folder under a Personal Data subfolder, and working copies in tmp/ are deleted when the run ends. `formats/system/external-systems.md` moves to version 6 and `system/external-systems.md` gains a Planned `password-manager` record (Category Identity, vendor chosen in `setup-application`) with an `All` User Setup row for a password manager with two-step login, confirmed on the person's word, and the Personal Data folder in the `google-drive` layout. `setup-application`, `.agents/skills/README.md`, `system/README.md`, and `docs/build-any-ai-application.md` follow. The fresh-context review found no miss.

# APP-0048
## Title
Skill groups: stage and role groups from the application's own processes and roles, an optional group key and name prefix, checked when a skill is added

## Kind
Feature

## Owner
springer@1to100.com

## Status
Done

## Opened
2026-12-18

## Request
### Statement
Skills fall into optional groups derived from the application itself: one stage group per lifecycle stage file in `process/` (here only `management`) and one role group per `Active` role slug in `system/user-roles.md`. A skill used only in one stage takes that stage's group, a skill used by one role and not stage-specific takes that role's group, and a skill that fits both takes the stage group. A skill declares its group in an optional `group:` front-matter key; a skill with no group is shared. A new grouped skill is named `<group>-<verb>-<object>`; existing skills keep their names. `scripts/check.py` checks groups and prefixes, the overlap review checks a new skill's group, and `.agents/skills/README.md` and `list-my-skills` show skills by stage group, then role group, then shared.

Source: arcbound's APP-0194

### Problem and Trigger
- The 25 skills under `.agents/skills/` sit in one flat namespace: nothing in a skill's name or front matter says which lifecycle stage or role it belongs to, so a person browsing or adding skills cannot tell. As an organization adds lifecycle stage files and skills, the flat list grows harder to read.
- `.agents/skills/AGENTS.md` sets every name as `<verb>-<object>`, and `scripts/check.py` warns when the first word is not in `SKILL_VERBS`. A stage or role prefix would be warned on, and no rule says when a prefix is right.
- `.agents/skills/README.md` is one flat table, and `list-my-skills` groups a role's skills by the process whose stages name them.
- Not yet seen in this repository, which has one lifecycle stage file; it affects everyone who adds or browses skills.

### Desired Outcome
- `.agents/skills/AGENTS.md` defines the groups: one stage group per lifecycle stage file in `process/`, named by its slug, and one role group per `Active` role slug in `system/user-roles.md`; stage before role; an optional `group:` front-matter key; no group meaning shared.
- Its naming rule carries the prefix: a new skill in a group is named `<group>-<verb>-<object>`, the verb check applying to the word after the prefix and the word count leaving the prefix out.
- Existing skills keep their names, held in a frozen list in `scripts/check.py`. Each one that clearly fits a group gets the `group:` key only from a classification the operator confirms before it is applied; the rest stay shared.
- `python3 scripts/check.py` errors on an unknown group, a stage-group skill named as a Stage Skill or Process Skill by a process outside its stage file, a role-group skill whose `roles` do not hold that role, a new skill whose name does not start with its group's prefix, and an ungrouped new skill whose name starts with a group prefix; it warns on the same for an existing skill, and on an ungrouped skill that clearly fits a group (named only by one stage file's processes, or holding only one role).
- The overlap review in `improve-process`, `upgrade-app`, `setup-application`, and `add-to-backlog` checks a new skill's group and prefixed name.
- `.agents/skills/README.md` and `list-my-skills` show skills by stage group, then role group, then shared.
- Checked by tests in `scripts/tests/test_check.py` for each error and warning above and for a prefixed new skill passing the verb check, by reading the regrouped README, by running `list-my-skills` for a role, and by `python3 scripts/check.py` passing.

### In Scope
- The group rule, the optional `group:` key, and the prefix in the naming rule in `.agents/skills/AGENTS.md`.
- Deriving the groups from `process/` and `system/user-roles.md`, so a new lifecycle stage file or role adds its group with no other edit.
- The frozen list of existing names and the operator-confirmed classification of the existing skills.
- The `scripts/check.py` checks and their tests.
- The overlap review in the four skills that carry it.
- The grouping in `.agents/skills/README.md` and `list-my-skills`.

### Out of Scope
- Renaming any existing skill.
- A fixed list of groups, or any group not derived from a lifecycle stage file or an `Active` role.
- Changing what any skill does.

### Mechanisms and Records Affected
- `.agents/skills/AGENTS.md`: the front-matter keys, the naming rule, and a new groups rule.
- The front matter of each existing `SKILL.md` the confirmed classification groups.
- `.agents/skills/README.md`: the inventory regrouped by stage group, role group, and shared, and its "Adding a skill" paragraph.
- `.agents/skills/list-my-skills/SKILL.md` and its README row.
- The overlap review in `.agents/skills/improve-process/SKILL.md`, `.agents/skills/upgrade-app/SKILL.md`, `.agents/skills/setup-application/SKILL.md`, and `.agents/skills/add-to-backlog/SKILL.md`.
- `scripts/check.py` (`SKILL_VERBS` naming check and `check_skills`), `scripts/tests/test_check.py`, and `scripts/README.md`.
- `docs/build-any-ai-application.md`, where it describes a skill's front matter.
- No format changes shape, and no client data migrates.

### Constraints
- The other naming rules hold: kebab-case, the verb list, no metaphor, person's name, or vendor name, and the folder name equal to `name`.
- The `roles` key is unchanged and stays the one place a skill's role binding lives.
- Process sovereignty is unchanged: a group never decides which stage a skill implements.
- APP-0039 also extends the overlap review in the same four skills; whichever is built second keeps both checks.

### Why Held
With one lifecycle stage file and 25 skills the flat list is still readable. It becomes urgent when an organization adds its first lifecycle stage file beyond `process/management.md` or its next grouped skill.

### Open Points
None

## Refined Requirement
Skills fall into optional groups derived from the application: one stage group per lifecycle stage file in `process/` (its file name without `.md`, here `management`) and one role group per `Active` role slug in `system/user-roles.md`, so a new lifecycle stage file or role adds its group with no other edit. A skill named as a Stage Skill or Process Skill only by one lifecycle stage file's processes takes that stage group; otherwise a skill whose `roles` hold exactly one role takes that role group; any other skill is shared. Stage wins: a skill fitting both takes the stage group, and a slug that is both a lifecycle stage file and a role names the stage group only. A skill declares its group in an optional `group:` front-matter key; `roles` stays the only role binding and a group never decides which stage a skill implements. A new grouped skill is named `<group>-<verb>-<object>`, the verb check applying after the prefix and the word count leaving it out; a shared skill never starts with a group prefix. The 25 existing skills keep their names, frozen in `EXISTING_SKILL_NAMES` in `scripts/check.py`; the prefix-required rule does not apply to them, and every other group check that errors for a new skill warns for them. `scripts/check.py` errors (new) or warns (existing) on an empty or unknown group, a stage-group skill named by a process outside its stage file, a role-group skill whose `roles` lack the role, a new grouped skill without the prefix, and a shared skill with a group prefix, and warns on an ungrouped skill that clearly fits a group. The one identical overlap and conformance review bullet in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` is extended to check the group and prefix. `.agents/skills/README.md` and `list-my-skills` show skills by stage group, then role group, then Shared. With every plan final, the existing skills are classified by the unambiguous rule alone: `review-application-health` takes `management`; `add-to-backlog`, `improve-process`, `process-backlog`, `remove-user`, `review-question-journal`, `review-source-backlog`, `setup-application`, `setup-user`, `update-legal-documents`, `update-product`, and `upgrade-app` take `system-administrator`; `review-open-issues` and `setup-client` take `customer-success-manager`; the other 11 stay shared.

## Acceptance Criteria
1. `.agents/skills/AGENTS.md` defines the stage and role groups derived from `process/` and `Active` roles, the optional `group:` key, shared as the default, stage before role, and stage winning a slug clash.
2. Its naming rule carries the `<group>-<verb>-<object>` prefix, with the verb check after the prefix and the word count excluding it, and names the frozen list of existing names in `scripts/check.py`.
3. The 14 classified skills carry `group:`, the other 11 carry none, and no skill is renamed.
4. `scripts/check.py` errors for a new skill and warns for an existing one on an empty or unknown group, a stage-group skill named by a process outside its stage file, a role-group skill whose `roles` lack the role, a new grouped skill without the prefix, and a shared skill with a group prefix; it warns on an ungrouped skill that clearly fits a group; a prefixed new skill passes the verb check; each has a test in scripts/tests/test_check.py.
5. The overlap and conformance review bullet is identical in the four skills that carry it and checks a new skill's group and prefixed name.
6. `.agents/skills/README.md` shows the inventory by stage group, then role group, then Shared, and `list-my-skills` presents a role's skills in that order.
7. `python3 scripts/setup-scripts.py --check`, `python3 scripts/check.py --all`, and `python3 scripts/run-tests.py --full` pass, and the shipped repository has no group finding.

## Plan
No root `AGENTS.md`, process, format, or data change. `.agents/skills/AGENTS.md` adds the optional `group` key, the Skill groups rule, and the prefix and frozen-list naming rule. `docs/build-any-ai-application.md` names the front-matter keys. Fourteen skills gain `group:` from the classification; the one overlap and conformance review bullet is extended identically in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app`; `list-my-skills` orders by stage group, role group, then Shared; `.agents/skills/README.md` is one table per group and its Adding a skill paragraph names the prefix. `scripts/check.py` gains `EXISTING_SKILL_NAMES` and the group checks, with tests in scripts/tests/test_check.py and its row in `scripts/README.md`. Finalised 2026-12-18. Working file tmp/backlog-plan-APP-0048.md (untracked).

## Dependencies
None

## Resolution
Done 2026-12-18. `.agents/skills/AGENTS.md` defines skill groups: one stage group per lifecycle file in `process/` and one role group per `Active` role, stage before role (a slug that names both is the stage group), declared in an optional `group` front-matter key, no group meaning shared, and a new grouped skill named `<group>-<verb>-<object>`; the 25 existing names are frozen and keep their names. The overlap and conformance review in `add-to-backlog`, `improve-process`, `setup-application`, and `upgrade-app` checks the group and prefix. 14 skills carry `group` (management: review-application-health; system-administrator: 11; customer-success-manager: review-open-issues, setup-client); 11 stay shared. `.agents/skills/README.md` and `list-my-skills` show skills by stage group, role group, then shared. `scripts/check.py` checks groups (ERROR for a new skill, WARN for an existing one) and reads the verb after a prefix, with tests in scripts/tests/test_check.py; `scripts/README.md` and `docs/build-any-ai-application.md` follow. The fresh-context review moved the folder-name rule back into the naming bullet.

# APP-0049
## Title
Processes are made of typed tasks: Type, Owner Role, and a GitHub issue only where a person may act
## Kind
Feature
## Owner
springer@1to100.com
## Status
Done
## Opened
2026-12-15
## Request
### Statement
Make a process a flat, ordered list of **tasks**, replacing stages.
- Each task declares a **Type**: who or what does the work, and whether a person is involved.
- Each task declares an **Owner Role**.
- Each task names its implementing skill or code.
- A run opens a GitHub issue only when it could need a person.
- Drop the retired and deprecated stage fields, and convert every process in the same change.
### Problem and Trigger
`formats/system/process.md` models a process as stages with six fields: Entry Criteria, Owner, Description, Graduation Criteria, Branching and Terminal Paths, and Stage Skill.
- **Who does the work is unclear.** A stage's Owner is either a role or an `Automation: On-Demand`, `Automation: Recurring (<schedule>)`, or `Automation: On Trigger (<trigger>)` line. Nothing tells apart a person working by hand; a person running a skill with the agent; an agent working alone on request, on a schedule, or on a trigger; a fresh-context agent reviewing another agent's work; and deterministic code. Most real stages are a person running a skill interactively, and the model has no name for that case.
- **Ownership gaps.** Automation stages have no owning role, so no one is named to trigger them or to receive their failures.
- **Duplicated stage starts.** Entry Criteria mostly restate the previous stage's Graduation Criteria. The real conditions (skips, mid-process entry from a trigger) are scattered across fields.
- **Overloaded skill field.** `Stage Skill` mixes skill slugs with the markers `Manual (Gap)` and `External (<System>)`. The deprecated `#### Implementing Skills` still has rules and checks attached.
- **Schedules sit in process prose.** A schedule or trigger is written in the stage's owner line, not next to the skill that runs it, so `setup-my-account` and the scheduler have no structured place to read it from.
- **Unattended runs can never finish.** Every Recurring or On Trigger run may only propose, and waits for review and a 3-Accepted-runs eligibility gate, even when the person who defined the task fully trusts the agent to execute it.
- **Record-only issues.** `scripts/sync-github.py` mirrors every in-flight run as a GitHub issue, even when no person needs to act on it.
### Desired Outcome
**Two levels only.** A process is an ordered list of tasks, `## Tasks` / `### Task N: <Name>`. There is no stage level. A process that grows too large is split into several processes.

**Task fields.** Each task has these fields, in order:
1. `#### Type`, one of:
   - `Manual`: a person does the whole task by hand from the Description's instructions. It names no skill.
   - `Agent Interactive`: a person runs the task's skill with the agent and takes the decisions it puts to them. This is the most common case. A skill is required.
   - `Agent On Demand`: the agent completes the task with no person once a person or an earlier task triggers it. A skill is required.
   - `Agent Scheduled`: the agent completes the task with no person, on its skill's front-matter `schedule`. The skill and mode are required.
   - `Agent Triggered`: the agent completes the task with no person when the event named in its skill's front matter occurs. The skill and mode are required.
   - `Agent Review`: a fresh-context agent reviews an earlier agent task's work, which its Description names. A skill is required.
   - `Code`: deterministic code does the work. `#### Code` is required and `#### Skill` is `None`.
2. `#### Owner Role`: required on every Type, a bullet list of `Active` role slugs. The first role owns the task and later roles are backups. On an agent or code task, the owner is who triggers it, or whose scheduled task runs it, and who receives it when it fails.
3. `#### Description`: on a `Manual` task, the instructions a person follows, including any external system the work is done in.
4. `#### Graduation Criteria`
5. `#### Branching and Terminal Paths`: every branch, including any skip to a later task.
6. `#### Skill`: one backticked slug, optionally followed by a backticked mode, or `None`.
7. `#### Code`: only on a `Code` task, naming `scripts/<file>.py <subcommand>` or `.github/workflows/<file>.yml`.

**Unattended means fully trusted.** An `Agent On Demand`, `Agent Scheduled`, or `Agent Triggered` task finishes and commits its result with no person. Its skill never asks a question and never skips a client for lack of input. Whether a task may run unattended is decided when the task and its skill are defined: a task whose skill could need a person's input or review is typed `Agent Interactive`. A scheduled or triggered run that only proposes, for a person to apply, is named in the Description of the `Agent Interactive` task that applies it; it is not a task of its own.

**How a task starts.** A task starts when the one before it graduates. Task 1 starts as the process's Cadence and Inputs say. A skip, or a trigger that enters mid-process, is named in the earlier task's Branching or in the Cadence. Entry Criteria are gone.

**Schedules and triggers live in the skill.** A skill gains front-matter `schedule` and `trigger` keys per mode, each with its owner role; that is their only home. `setup-my-account` schedules recurring duties from them.

**Proactive runs.**
- `system/proactive-runs.md` logs every `Agent Scheduled` and `Agent Triggered` run in the same commit as its result.
- A new Run Outcome, `Completed`, means the run finished and committed its result; `Proposal` holds the commit hash.
- A failure is logged `Failed` and raises one Open Item for the task's first Owner Role (a client issue through `scripts/client-issues.py`, or a line on an existing issue).
- The propose-only rule, the Proposed/Accepted/Corrected/Rejected review cycle, `Skipped`, and the 3-Accepted-runs eligibility gate are retired for new runs. `scripts/proactive-runs.py` reports these tasks and their recent runs without judging eligibility.

**Run issues.**
- `scripts/sync-github.py` mirrors an In Flight row of `clients/<slug>/process-runs.md` as an `In Flight Run` issue only when its process has a `Manual` or `Agent Interactive` task, or a branch that hands it to a person. A process made only of agent and code tasks gets no run issue.
- The issue title names `Task N: <Name>`, and it is assigned from the current task's Owner Role.
- No issue is ever opened and closed only as a record.
- Existing mirrored issues are retitled on the next normal sync.

**Task view.** `check.py --tasks` prints every task with its Type, Owner Role, Skill or Code, and schedule or trigger.
### In Scope
**`formats/system/process.md` (version bump):**
- The task template, and a Task Types vocabulary with columns for Human Attention, Skill, and Code requirement.
- Rules for Types, Owner Role, unattended tasks, run issues, and the task view.
- Checks:
  - the seven fields in order, none empty;
  - retired fields and stage headings are errors;
  - the Type is from the vocabulary;
  - a skill is required on every agent Type and is `None` on `Manual` and `Code`;
  - a `Code` task's path exists;
  - an `Agent Scheduled` or `Agent Triggered` task's skill and mode match a `schedule` or `trigger` entry whose owner is the task's first Owner Role (error);
  - a `schedule` or `trigger` entry whose skill no task names, in its Skill or backticked in its Description, is a warning (entries owned by all users are exempt);
  - the skill's roles hold the task's roles (warning);
  - a Management process names exactly one skill across its tasks.

**Skill front matter:** `schedule` and `trigger` keys per mode, each with an owner role, defined in `.agents/skills/AGENTS.md` and checked by `check.py`.

**Every process file:** migrated in the same change, with file versions bumped.
- Types are classified by these rules:
  - an old `Automation` owner becomes `Agent On Demand`, `Agent Scheduled`, or `Agent Triggered` by its mode, or `Agent Review` for review steps;
  - `Manual (Gap)` and `External (…)` become `Manual`, unless a skill walks the person through the work, in which case `Agent Interactive`;
  - an unattended skill that asks a question or needs review becomes `Agent Interactive`;
  - everything else becomes `Agent Interactive`.
- An old Automation stage's Owner Role becomes the process's Supervisor Role.
- Entry Criteria are dropped. Each real condition moves, without loss, into the previous task's Branching, the task's own Description ("Runs only when …; otherwise …"), or the Cadence or Inputs.
- Application Health Review migrates as two `Agent Interactive` tasks.

**Wording across the framework:** `process/README.md`, `process/AGENTS.md`, root `AGENTS.md` (version bump), `.agents/skills/AGENTS.md`, `.agents/skills/README.md`, every skill, `formats/README.md`, `docs/build-any-ai-application.md`, and every format, system record, and seed that names a process stage:
- `Stage N` becomes `Task N`;
- `Stage Skill` becomes `Task Skill` in prose and `#### Skill` as the field;
- "stage owner" becomes "task owner";
- `Manual (Gap)` becomes a `Manual` task.

**Formats with a stage column** (version bumps, active data migrated):
- `formats/clients/process-runs.md`: `Stage` becomes `Task`, and `Automation` becomes `Agent` in Responsible.
- `formats/system/question-journal.md`: `Stage` becomes `Task`; closed rows keep their values.
- `formats/system/proactive-runs.md`: `Stage` becomes `Task`, the `Completed` outcome is added, and the rules above apply.
- `formats/system/work-layer.md` and `system/work-layer.md`: the In Flight Run issue type and the mirror-only-where-a-person-may-act rule.

**Scripts:**
- `check.py`: the task parser and checks, `--tasks`, the front-matter schedule and trigger checks, column and version expectations, and messages reworded to tasks.
- `sync-github.py`: task titles, owner assignment, and the mirror rule.
- `proactive-runs.py` and `management-checklist.py`: read tasks.
- Tests and `scripts/README.md`.
- **Later changes.** The change also covers what APP-0035 to APP-0048 added after this item was written: Billing Review in `process/management.md`, the skill-groups rule (the lifecycle stage grouping keeps its name), the process-first and overlap-and-conformance wording that names a skill's process stage, users with several roles and the onboarding role, and the onboarding runs `update-contracted-products` opens from a product's `## Onboarding`.
### Out of Scope
- Per-task hours for capacity calibration by role (a handoff comment or sub-issues); a possible later item.
- A sub-issue per task: runs keep one issue.
- Changing client issue (`client-issues.py`) or Backlog Item issue models.
- New GitHub project fields.
- Calibrating capacity from per-task hours.
- A separate live migration of GitHub issues: the next normal sync retitles them.
- An account-owner token in Owner Role.
- Rewriting frozen history: archives, prior plans, transcripts, decision rows, closed journal rows, completed run rows, existing proactive-run rows, Done backlog items, and upgrade plans.
- Renaming unrelated uses of "stage": the lifecycle stage file grouping (`# Lifecycle Stage:`), and domain vocabularies such as a sales pipeline's deal stage.
- Changing any client-facing product terms text.
### Mechanisms and Records Affected
- **Global context:** root `AGENTS.md`.
- **Processes:** `process/management.md`, `process/README.md`, and `process/AGENTS.md`.
- **Formats:** `formats/system/process.md`, `formats/clients/process-runs.md`, `formats/system/question-journal.md`, `formats/system/proactive-runs.md`, `formats/system/work-layer.md`, `formats/system/global-context.md`, `formats/README.md`, and every format whose prose names a process stage.
- **Skills:** `.agents/skills/AGENTS.md`, `.agents/skills/README.md`, and every SKILL.md naming a stage, in particular `find-next-steps`, `list-my-skills`, `train-me`, `setup-my-account`, `improve-process`, `setup-application`, `upgrade-app`, `review-application-health`, `report-client-status`, and `update-client-engagement`.
- **Scripts:** `scripts/check.py`, `sync-github.py`, `proactive-runs.py`, `management-checklist.py`, `scripts/tests/`, and `scripts/README.md`.
- **Data and docs:** every client's and practice client's `process-runs.md`; the headers of `system/question-journal.md`, `system/proactive-runs.md`, and `system/work-layer.md`; practice and training seeds; `docs/build-any-ai-application.md`.
### Constraints
- **Migration order.** Each downstream application converts on its next template upgrade (`upgrade-app`); applications whose processes still carry `#### Implementing Skills` convert straight to tasks.
- **One change.** The format, every process, every skill, the scripts, and all active data move together. A version bump requires migrating active documents and updating `check.py` in the same change.
- **No lost conditions.** No condition carried by a dropped Entry Criteria may be lost.
- **One home for schedules and triggers.** Each lives only in its skill's front matter, never in a process.
- **Unattended means no input.** An unattended task's skill never asks a question and never skips for lack of input.
- **One meaning for Manual.** It means purely by hand. A person working through a skill is `Agent Interactive`.
- **Client isolation and the existing `Never` rules hold.**
- **Full checks.** `check.py --all` and the full test suite pass at merge.
### Why Held
None
### Open Points
None
## Refined Requirement
A process is an ordered list of tasks (`## Tasks`, `### Task N: <Name>`) with the fields Type, Owner Role, Description, Graduation Criteria, Branching and Terminal Paths, Skill, and Code on Code tasks only; the stage fields are retired and are errors. The Task Types are Manual, Agent Interactive, Agent On Demand, Agent Scheduled, Agent Triggered, Agent Review, and Code. A task starts when the one before it graduates; every former entry condition moves into the Cadence, a Description, or the Branching. Schedules and triggers live only in skill front matter as `schedule` and `trigger` entries (mode, cadence or event, action Run, Propose, or Remind, owner role), from which `setup-my-account` schedules duties. Unattended tasks are fully trusted: their skill never asks and never skips for lack of input, and commits its result and its proactive-run row in the same commit, recording the hash of the commit the run started from; a failure logs Failed and raises one Open Item (a Gap client issue for a client run; for a non-client run, the environment's failure notice and a listing in the next Application Health Review). Responsible on non-person tasks, Code included, is `Agent`. Propose entries remain for work a person applies in an Agent Interactive task and are not logged as proactive runs. A Run entry no task names is an error. Run issues are mirrored only for processes with a Manual or Agent Interactive task, titled by the current task and labelled with its first Owner Role. `check.py --tasks` prints every task. The skill-group rule keeps the stage group name and reads the task Skill field. Both Management processes become two Agent Interactive tasks. Decisions D1 to D23 are in the working plan.
## Acceptance Criteria
1. The process format (version 11) defines the task template, the Task Types vocabulary, and the rules for Types, Owner Role, unattended tasks, how a task starts, run issues, the task view, and converting a stage-based process; no Automation Modes remain.
2. `check.py` reports errors for missing, misordered, or empty task fields, every retired stage field or heading, an unknown Type, a Skill or Code field that does not fit the Type, a Code path that does not exist, a scheduled or triggered task without a matching Run entry owned by its first Owner Role, a Run entry no task names, a malformed entry, and a Management process with other than one skill; it warns on an unused Propose or Remind entry and on a task role missing from the skill's roles.
3. Skill front matter is the only home for schedules and triggers, with its shape defined in `.agents/skills/AGENTS.md`.
4. `process/management.md` (version 6) holds both Management processes as two Agent Interactive tasks each, with no former entry condition lost, and both Management skills carry a Monthly Remind entry owned by their task's role.
5. process-runs (version 4), question-journal (version 4), proactive-runs (version 2), work-layer (version 6), and product (version 6) are bumped and their documents migrated.
6. Unattended skills never ask or skip; `setup-my-account` schedules from front-matter entries for the roles a user holds; a failed run logs Failed and raises one Open Item; `proactive-runs.py` lists scheduled and triggered tasks and recent runs with no eligibility verdict.
7. `sync-github.py` mirrors a run only for a process with a Manual or Agent Interactive task, titled by the current task and labelled with its first Owner Role, and an agent-only process gets no issue.
8. `python3 scripts/check.py --tasks` prints every task with its Type, Owner Role, Skill or Code, and any schedule or trigger.
9. `update-contracted-products` opens onboarding runs at Task 1 or a named task.
10. The skill-group, process-first, and overlap-and-conformance wording names process tasks; root `AGENTS.md` is version 7.
11. `improve-process` and `upgrade-app` convert stage-based processes straight to tasks.
12. No stage wording remains outside history, the conversion rule, and the retired-field checks.
13. No per-task hours, sub-issues, new GitHub fields, or client-issue or backlog-issue model change; client isolation and every Never rule hold.
14. setup-scripts --check, check.py --all, and run-tests.py --full pass, and a fresh-context review, including a pass for lost entry conditions, finds no miss.
## Plan
1. Global context: root `AGENTS.md` version 7 and `formats/system/global-context.md` version 7.
2. Process: `process/management.md` version 6 and `process/README.md`.
3. Formats: process 11, process-runs 4, question-journal 4, proactive-runs 2, work-layer 6, product 6; prose in user-roles, users, external-systems, and `formats/README.md`.
4. Data: the three practice process-runs.md headers, `system/question-journal.md`, `system/proactive-runs.md`, `system/work-layer.md`, `system/README.md`.
5. Subtree AGENTS.md: `process/AGENTS.md`, `clients/AGENTS.md`, `system/AGENTS.md`.
6. Skills: `.agents/skills/AGENTS.md`, `.agents/skills/README.md`, find-next-steps, setup-my-account, improve-process, setup-application, add-to-backlog, upgrade-app, list-my-skills, train-me, report-client-status, remove-user, update-client-owner, update-contracted-products, update-product, review-question-journal, review-application-health, management-review-billing.
7. Scripts: `scripts/check.py`, `scripts/setup-scripts.py`, `scripts/sync-github.py`, `scripts/proactive-runs.py`, scripts/tests/test_check.py, `scripts/README.md`.
8. Docs: `docs/build-any-ai-application.md` and the root `README.md`.

Finalised 2026-12-23; the operator accepted decisions R1 to R5 as recommended. Working file tmp/backlog-plan-APP-0049.md (untracked).
## Dependencies
None
## Resolution
Done 2026-12-23. A process is now an ordered list of typed tasks: `formats/system/process.md` version 11 defines `## Tasks` with Type, Owner Role, Description, Graduation Criteria, Branching and Terminal Paths, Skill, and Code, the Task Types vocabulary, and the rule for converting a stage-based process; the stage fields are retired and `scripts/check.py` reports them as errors. `process/management.md` (version 6) holds both Management processes as two Agent Interactive tasks each, with every former entry condition kept in the Cadence or a Description. Schedules and triggers live only in skill front matter (`.agents/skills/AGENTS.md`); review-application-health and management-review-billing carry Monthly Remind entries, and setup-my-account schedules from them. Unattended tasks commit their result and proactive-run row together or log Failed and raise one Open Item. Formats bumped and documents migrated: process-runs 4, question-journal 4, proactive-runs 2, work-layer 6, product 6, global-context 7, with root `AGENTS.md` version 7. `scripts/check.py` gains the task checks, front-matter entry checks, and `--tasks`; `scripts/sync-github.py` mirrors runs only where a person may act; `scripts/proactive-runs.py` is rewritten; `scripts/setup-scripts.py` ignores nested front matter; tests in scripts/tests/test_check.py. find-next-steps, setup-my-account, update-contracted-products, upgrade-app, improve-process, and the other skills naming stages, the AGENTS files, READMEs, and `docs/build-any-ai-application.md` follow. The fresh-context review converted leftover stage wording in four files, fixed a cross-reference in the build guide, and added two tests; it confirmed no former entry condition was lost.
