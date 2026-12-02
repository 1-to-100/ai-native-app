---
title: Application Backlog
format: system/application-backlog
format_version: 3
created: 2026-10-22
created_by: springer@1to100.com
updated: 2026-12-02
updated_by: springer@1to100.com
---

# APP-0001
## Title
Move application data storage to a Google shared drive

## Status
Proposed

## Opened
2026-11-03

## Request
### Statement
Move over system and client storage from Github in the repository into a Google Drive folder. The work here would include setting up a standard shared drive (https://knowledge.workspace.google.com/admin/drive/set-up-shared-drives-for-your-organization) in Google drive for the application, having that drive contain a standard set of folders specific to the app, and then storing all the application data there. The idea is that this allows users to view all the content directly in Google docs and edit it through Google docs in addition to through the edits in the application directly. Introduces an integration dependency and setup per user for Google Drive which we are happy to have.

### Problem and Trigger
All application data (`system/`, `clients/`, `archive/`) lives only as Markdown in the GitHub repository. People who do not use Git or a code editor cannot view it or edit it in Google Docs. Raised by the operator on 2026-11-03. It affects every user of the application, especially sales and customer-success roles.

### Desired Outcome
Someone not in the conversation can check each of these:
1. A Google shared drive exists for the application with `system/`, `clients/` and `archive/` folders at its root, and `system/external-systems.md` holds an `Active` `google-drive` record (category `Files`) whose `## Link` is that drive.
2. Every system record, client document, archived item and inventory (`system/`, `clients/`, `archive/`) is a native Google Doc in the matching folder. Each Doc has a last tab named "Document Control" holding a two-column Key/Value table of its metadata.
3. A person's edit in Google Docs is seen by an agent on its next read.
4. An agent's edit appears in Google Docs.
5. Every skill that writes a governed Drive document ends by re-reading it and applying the format check from its format's `## Checks`. `check.py` lints only the repository's own files, and nothing is exported.
6. `setup-application` verifies that the drive, its standard folders, and the `external-systems` link exist. `setup-my-integrations` verifies that each user's own connector can open the drive's root and that the user has edit rights.

### In Scope
- A one-time setup: a Google Workspace admin creates the shared drive. `setup-application` creates the standard folders through the connector, verifies them, and records the `google-drive` system with its link in `system/external-systems.md`. `formats/system/external-systems.md` gains a `## Link` section (version 2), and `check.py` requires a link on an `Active` Google Drive record.
- Drive becomes the only store for `system/` data, `clients/<slug>/` folders, `archive/<slug>/` items, and the inventories `system/README.md`, `clients/README.md` and `archive/README.md`. These are native Google Docs, and the agents keep the inventories current.
- Agents reach Drive through each user's own Google Drive connector. `setup-my-integrations` walks each user through it. There is no local sync folder.
- Each document's metadata moves into a last tab named "Document Control" holding a Key/Value table (`title`, `format`, `format_version`, `created`, `created_by`, `updated`, `updated_by`, plus `client` for client documents). The body sits in the first tab. `formats/README.md` and every format's Header section describe this, with a version bump on every format.
- `updated` and `updated_by` stay required. They are set from Drive's last-modified date and last-modifying user's email whenever an agent touches or reconciles a document.
- Agents apply a basic format check after every write, and repair minor structural variances from human edits on the next write, telling the operator what changed.
- Before each write the agent re-reads the document and, if its revision changed, re-reads and redoes the edit.
- Drive version history and trash are the audit trail. Agents never trash or overwrite a record without reading it first. Retiring a client moves its folder to `archive/<slug>/`.
- `check.py` and its tests are narrowed. Its checks of `system/`, `clients/`, `archive/` and the cross-record checks are removed. `--staged` applies only to files still in Git.

### Out of Scope
- Per-client Drive permissions (`APP-0002`).
- A Git mirror or two-way sync with the repository.
- Drive for desktop or local sync.
- Sheets or Slides as record forms.
- Automated shared-drive creation.
- Any provider other than Google Drive.
- Moving `process/`, `formats/`, skills, scripts, `docs/` or any `AGENTS.md` out of Git.

### Mechanisms and Records Affected
- **Global context and docs:** root `AGENTS.md`, `system/AGENTS.md`, `clients/AGENTS.md` (both stay in Git with updated rules), `README.md`, and `docs/build-any-ai-application.md` (its Git and Markdown storage sections).
- **Formats:** `formats/README.md` and every format in `formats/system/` and `formats/clients/` (Document Control tab, version bump), plus `external-systems` version 2 with `## Link`.
- **Scripts:** `scripts/check.py` and its tests are narrowed as above. `scripts/README.md` is updated.
- **Skills:** `setup-application`, `setup-my-integrations`, `setup-client`, `update-user`, `add-to-backlog`, `process-backlog`, `improve-process`, `review-open-issues`, `review-question-journal`, `train-me` and `upgrade-app`, plus `.agents/skills/README.md`. The skills that write governed documents gain the format-check step. Skills that commit keep committing only mechanism changes in Git.
- **Records:** a new `google-drive` record in `system/external-systems.md`, and the existing system records move to Drive.
- **Migration:** users, external systems, backlog and journal are empty and there are no client folders, so only the three roles in `system/user-roles.md` carry content. Each empty record is recreated as a Doc. This row and its siblings are recreated in Drive unchanged when the move happens.

### Constraints
- Drive permissions are not per client, so every shared-drive member can open every client folder. Drive membership is limited to people who may see all clients' data and is managed manually by a Workspace admin. "Never reference another client" stays a rule on agent behavior, and `## Assigned Clients` stays routing metadata and does not control Drive access.
- No credential, API key or token is stored anywhere. The shared drive link is not a secret.
- The "never delete" rules still apply to people, roles, backlog rows, journal rows and client folders. The app cannot stop a person from deleting a Doc in Drive. This is recorded as a limitation, and the admin steps advise that only managers can delete.
- Header, `None`, Display Name and heading-level rules stay the same. Only where the metadata is held changes.
- `created_by` and `updated_by` always hold a human's email address.

### Why Held
It waits until the operator prioritizes it, and it is cheaper the earlier it lands because no data exists yet. It becomes urgent when the first client is onboarded with `setup-client` or the first non-developer needs to edit application data.

### Open Points
- Whether the Google Docs connector can create, name, order and read a "Document Control" last tab. A test document created and read back through the connector would answer this.
- How agents write headings, tables and bullets into native Docs with the format's structure intact (conversion on upload versus batch updates). A test document written both ways and read back would answer this.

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

# APP-0002
## Title
Enforce per-client Drive folder permissions

## Status
Proposed

## Opened
2026-11-03

## Request
### Statement
We can not enforce this for now as, invariably, the permissions will get a lot out of synch. Add that requirement as a future backlog item. ("This" is the question of whether Drive permissions should enforce that a user only sees the clients in their `## Assigned Clients`.)

### Problem and Trigger
Under `APP-0001`, Drive permissions are not per client, so every shared-drive member can open every client folder. This was raised on 2026-11-03 when the operator declined to enforce per-client access because permissions would drift out of step with assignments. It affects any user who should see only some clients.

### Desired Outcome
Each `clients/<slug>/` folder is restricted to users whose `## Assigned Clients` include the slug, plus drive managers. Someone can check this by listing a client folder's permissions and comparing them to the assignments.

### In Scope
- Restricted, non-inheriting per-client folders.
- `update-user`, `setup-client` and the retire step keeping access in line with assignments.
- A drift report comparing folder permissions to `## Assigned Clients`.

### Out of Scope
- Per-document permissions.
- Shared-drive membership management.
- The `system/` folder.

### Mechanisms and Records Affected
`update-user`, `setup-client`, `setup-my-integrations`, the `google-drive` record in `system/external-systems.md`, and `AGENTS.md`.

### Constraints
`## Assigned Clients` stays routing metadata, and no client fact enters `system/`.

### Why Held
Permissions drift out of sync with assignments. It becomes urgent when people who must not see all clients, such as outside collaborators, need access to the drive.

### Open Points
- How to keep Drive permissions in step with `## Assigned Clients` without drift. A design of the sync or drift-check mechanism would answer this.

## Refined Requirement
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
- APP-0001

## Resolution
None

# APP-0003
## Title
Owner-scoped backlog: Kind and Owner on every item, and process-backlog shows only the operator's open items

## Status
Proposed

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
- The Kind vocabulary (for example Feature, Bug, Chore). The operator would answer this in refinement.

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

# APP-0004
## Title
Skill governance: role-bound skills, a Process Skill and Stage Skill per process, and a no-duplicate gate

## Status
Proposed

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
- Where the cross-process "what is due for me" list lives once a process has a Process Skill, and whether `whats-next` is kept, merged, or retired. Refinement would answer this after reading `whats-next` against the Process Skill contract.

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

# APP-0005
## Title
my-skills skill and a required skill summary

## Status
Proposed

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
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
- APP-0004

## Resolution
None

# APP-0006
## Title
Skill naming rule: one verb-object convention, checked

## Status
Proposed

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
- The verb list and which current skills are exempt. Refinement would answer this from the current skill names.

## Refined Requirement
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
- APP-0004

## Resolution
None

# APP-0007
## Title
Management processes: target scope and default cadence on every process, and a due-or-completed management checklist

## Status
Proposed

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
- Which one example review the template ships, and how Reporting is modeled. Refinement would answer this.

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

# APP-0008
## Title
Fast standard check and test runs: framework-and-changed-clients scope and a parallel test runner

## Status
Proposed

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
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
None

## Resolution
None

# APP-0009
## Title
Date-proof checks and tests: one simulated today

## Status
Proposed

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
- The override variable's name. Refinement would name it for this application.

## Refined Requirement
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
- APP-0008

## Resolution
None

# APP-0010
## Title
GitHub as the work layer: one definition of what lives where, issue-based work tracking, and automated sync

## Status
Proposed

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
- Whether GitHub is built into the template or stays optional.
- How much of an approved work item moves out of repository files into its issue.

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

# APP-0011
## Title
Proactive runs: skills that run on a schedule or a trigger

## Status
Proposed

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
- Where schedules and triggers are defined and what runs them. Refinement would answer this.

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

# APP-0012
## Title
Catalog maintenance skill: update-product discovery and, optionally, one file per product

## Status
Proposed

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
- Whether the catalog stays one file or becomes one file per product. Refinement would answer this once the catalog's size is known.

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

# APP-0013
## Title
Stable cross-references: formats, skills, and prose must not carry stale version or stage-number citations

## Status
Proposed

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
- The exact citation patterns the check recognizes. Refinement would answer this by sampling current files.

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

# APP-0014
## Title
Decision-log integrity checks: continuous numbering, one log, and no downgrade of a log defect

## Status
Proposed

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
None

## Acceptance Criteria
None

## Plan
None

## Dependencies
None

## Resolution
None

# APP-0015
## Title
Tune decision-log detail so it records only substantive decisions that inform future decisions

## Status
Proposed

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
- The decision-log integrity checks (`APP-0014`).
- Decision rows in the application's own backlog.

### Mechanisms and Records Affected
`formats/clients/decision-log.md` and `formats/clients/open-items.md` (the close rule), `.agents/skills/review-open-issues`, `.agents/skills/improve-process` (the review closure), `scripts/check.py` and its tests, and `AGENTS.md`.

### Constraints
History rows are never removed or reworded, the log stays per client, and no client fact enters `system/`.

### Why Held
It becomes urgent when a client's log is long enough that an agent stops finding the decisions that matter.

### Open Points
- The exact significance test. The recommendation is that a decision is recorded only if it changes a document's structure or a rule, or would plausibly change how a future question is answered.
- Whether an issue closed with no row is still recorded somewhere, such as a line on the closed issue.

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
