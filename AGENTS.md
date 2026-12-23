# AGENTS.md — global context (version 7)

# Application Overview
This repository is an AI-native application built on the 1 to 100 repeatable factory framework defined in `docs/build-any-ai-application.md`. People and agents read and write the same structured Markdown documents under explicit process contracts (`process/`), document schemas (`formats/`), procedural skills (`.agents/skills/`), and deterministic verification scripts (`scripts/`). Shared application data lives in `system/`. Client-specific data lives in `clients/<slug>/`. In its starting state, this repository is ready for the operator to run `setup-application` to configure it, or to run `setup-client` and `improve-process` directly.

# Scope and Out of Scope
## In Scope
- Defining and running task-by-task business processes in `process/`, grouped into lifecycle stage files governed by `formats/system/process.md`, where every task is typed (how much human attention it takes) and owned by a role from `system/user-roles.md`.
- Enforcing structured Markdown schemas in `formats/system/` and `formats/clients/`, and holding the contracts for documents in external systems in `formats/external/`.
- Storing people (with their assigned clients), roles, external-system guidance, the optional catalog of products the organization sells, the operating organization's identity (`system/organization.md`), the standard legal document set (the Master Subscription Agreement and the policies it incorporates, in `system/legal/`), the application backlog, and the question journal in `system/`.
- Executing repeatable process tasks through skills in `.agents/skills/` and verifying every change with `scripts/check.py`.
- Evolving the application's mechanisms atomically through `improve-process`, and upgrading the repository to the current template paradigm through `upgrade-app`.

## Out of Scope
- Upstream prospect discovery or external sales execution prior to a client being onboarded through `setup-client`, unless added via `setup-application` or `improve-process`.
- Storing credentials, secrets, API tokens, or unredacted payment details.
- Bespoke, unversioned chat workflows that leave no durable record in this repository.
- Client business facts, client-specific commercial terms, contacts, or cross-client comparisons inside `system/`.

# Target AI Environment
## Vendor
Claude

## Skill Invocation
Invoke skills in Claude Code as `/<skill-name>` (exposed via `.claude/skills/<skill-name>` symlinks to `.agents/skills/<skill-name>`). Run `python3 scripts/setup-scripts.py --env <claude|openai|gemini>` during `setup-application` if you switch this repository to OpenAI (`$<skill-name>`) or Gemini (`@<skill-name>`). For Claude, the same script also writes the agent's permission settings (`.claude/settings.json`) from the `## Agent Permissions` of the `Active` records in `system/external-systems.md`.

## Native Capabilities
Optimized for Claude Code slash commands, fresh-context subagents for verification and research, and Claude Artifacts when generating client-facing decks or review drafts from repository data.

# Before You Act
1. Read `process/README.md`. When a process in a lifecycle stage file in `process/` governs the work, read that process section for its tasks, each task's Type and Owner Role, graduation criteria, branching paths, and where a task stops. The skills that ship with this template carry those rules themselves.
2. Read `.agents/skills/README.md` to see the inventory of skills before executing one. If a skill covers the task, invoke it by name (`/setup-application`, `/setup-client`, `/improve-process`) rather than improvising the procedure by hand.
3. Read `formats/README.md` and the governing format contract in `formats/system/`, `formats/clients/`, or `formats/external/` for every document you will write or edit. The format contract is the single source of truth for that document's header, sections, and vocabularies.
4. Read the nearest subtree `AGENTS.md` before editing files in that directory. During client-specific work, follow `system/AGENTS.md`: read users, roles, and external-system guidance, and treat a user's `## Assigned Clients` as the clients that user may serve.
5. Read `scripts/README.md` before running a script.
6. When bootstrapping, configuring, or restructuring the application, read `docs/build-any-ai-application.md`.

# Every File
- Every governed Markdown file under `system/` opens with the system YAML header defined in `formats/README.md`. Every governed Markdown file under `clients/` opens with the client YAML header. Neither header adds keys unless its format contract explicitly adds `status`.
- The `format` key is the namespaced identifier of the contract under `formats/`, such as `system/users`, `clients/client`, or `external/<name>` (the three namespaces `system/`, `clients/`, and `external/`). The document follows that format exactly: the sections, their order, their heading levels, and vocabulary values written as Display Names.
- A change to `system/external-systems.md` that adds a system, changes a record's `## Agent Permissions`, or changes its `## Status` runs `python3 scripts/setup-scripts.py --env <vendor>` for the vendor in `## Vendor` and commits that vendor's updated permission settings (`.claude/settings.json` for Claude) in the same change. The settings file is written only by that script.
- Keep every file you touch in format as you go. Run `python3 scripts/check.py` before you commit and fix every error it reports.
- `updated` and `updated_by` change in every commit that touches a governed file. `created_by` and `updated_by` always hold the human operator's email address—never a name, handle, or agent identifier.
- A required section with nothing to say holds the single line `None`. An empty multi-record registry is the single line `None`. Never delete a section the format lists.
- References use namespaced format identifiers, exact heading text for records inside a multi-record file, and exact Display Names for vocabulary values. Every reference must resolve.
- A client deliverable (a report, deck, or any document built to deliver to a client) is built natively, exported as a PDF to that client's own Google Drive folder, and sent from a Gmail draft, as an attachment or a Drive share, by a person; never by the agent. A Claude artifact or a chat answer is a working view, never the delivery itself.
- Every month subfolder, in this repository and in Google Drive, is named `YYYY-MM`.
- Interstitial working files, drafts, proposals, and setup reports go in `tmp/` (which is git-ignored) and are never committed. Upgrade plans written for `upgrade-app` go in `docs/upgrades/`.
- When a skill and a format disagree, the format wins; fix the skill. When a process and a skill disagree, the process states the business intent and the skill is brought to it—unless the format forbids it, in which case the format changes first or the process yields.
- A skill carries out only a process task a process in `process/` defines, work such a task calls for, or a shipped procedure that carries its own task rules. A new or changed skill that conflicts with a current process (it contradicts a task's Type, Owner Role, graduation criteria, branches, records, or the process's rules) is not added or changed until the process changes first through `improve-process`; a wanted change to what a task does goes to the process before the skill.

# Never
- Never delete a client folder, a catalog item, a prior plan, a built deliverable, a user, a role, a backlog item, a journal row, or a closed issue. Retire a client folder by moving it to `archive/<slug>/` with an `ARCHIVED.md` note. Retire a person or role by status. Remove a client slug from a user's assigned clients to end that access.
- Never remove or reword a row in a `# Decisions`, `# Closed`, or other history table. A reversal is a new row.
- Never invent a fact, a metric, a quote, a reason to believe, a client reaction, or a commercial term. Write `None` and open a client issue in GitHub through `scripts/client-issues.py` when a client source is silent.
- Never store credentials, API keys, passwords, or unredacted payment card or bank numbers anywhere in this repository.
- Never keep or send a shared or client login anywhere but the organization's password manager (the `password-manager` record in `system/external-systems.md`). A login is never sent by email, Slack, or chat, and the agent never reads or handles one.
- Never let personal data about anyone other than the client's primary contact in `client.md` (the client's own customers, leads, or attendees) enter this repository, a commit, a GitHub issue, or Slack. It lives only in the client's own Drive folder, under `Personal Data/` (the `google-drive` record), and a working copy in `tmp/` is deleted when the run ends.
- Never change a client's fee except through a signed change order or a `decision-log.md` row recording the client's written agreement (`formats/clients/decision-log.md`). A verbal reduction, waiver, or credit has no effect until it is recorded.
- Never incur or pass on a cost paid to a third party for a client without the client's written approval, recorded as a `decision-log.md` row.
- Never send client material to an AI service that is not an `Active` record of Category `AI` in `system/external-systems.md`. An `AI` record becomes `Active` only when the operator confirms the vendor and model provider review the AI Usage Policy (`system/legal/ai-usage-policy.md`, Section 10) requires is done.
- Never let one client folder under `clients/<slug>/` reference, copy from, or compare against another client folder.
- Never store a client business fact in `system/`. A client slug in a user's `## Assigned Clients` is routing metadata only.
