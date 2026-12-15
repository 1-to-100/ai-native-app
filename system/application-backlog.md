---
title: Application Backlog
format: system/application-backlog
format_version: 5
created: 2026-10-22
created_by: springer@1to100.com
updated: 2026-12-15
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
Processes are made of typed tasks: Type, Owner Role, and a GitHub issue only where a person may act
## Kind
Feature
## Owner
springer@1to100.com
## Status
Proposed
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
### Out of Scope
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
- **Per-task hours.** Whether a later item should add per-task hours (a handoff comment, or sub-issues) for capacity calibration by role.
- **Migration order.** Each downstream application migrates on its next template upgrade (`upgrade-app`). Applications whose processes still carry `#### Implementing Skills` convert straight to tasks.
## Refined Requirement
None
## Acceptance Criteria
None
## Plan
None
## Dependencies
None
## Resolution
None
