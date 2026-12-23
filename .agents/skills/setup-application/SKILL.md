---
name: setup-application
description: Configure shared system records, complete reserved framework files, and set this repository up from scratch when those files are missing.
roles: system-administrator
group: system-administrator
summary: Configure the shared system records and framework files, or set the repository up from scratch.
---

# setup-application

## When to use

Use this skill to configure the application. With an operator request, change the `system/` files that request requires. With no request, scan the reserved framework files and `system/`, then interview the operator until required setup is complete. A repository with those files missing is set up from scratch. Also use this skill to choose external systems and to finish the shared administration those systems need.

## Boundaries

This skill covers application setup in `system/` and the framework contracts. Client onboarding is `setup-client`. A domain workflow created during setup is its own file in `process/`. A template upgrade is `upgrade-app`. A change to a process, format, skill, or checker is `improve-process`.

- **Entry.** The operator invokes this skill with a configuration request, or with no request, and `docs/build-any-ai-application.md` is readable.
- **Overlap and conformance review.** Before creating a new skill or changing what an existing skill does (a new or changed mode, task, branch, schedule or trigger entry, record it writes, or stop), give a fresh-context subagent the skill's purpose and name (and, for a change, the change), the inventory in `.agents/skills/README.md`, and every lifecycle stage file in `process/`. It names every skill, or mode of a skill, that already covers the work; says whether the name follows the convention in `.agents/skills/AGENTS.md`; says which group the skill takes under the Skill groups rule there (the stage group when only one lifecycle stage file's processes name it as a Task Skill or Process Skill, otherwise the role group when its `roles` hold exactly one role, otherwise shared) and whether a new skill's name starts with that group's prefix; and names the process task the skill carries out, the task whose work calls for it, or that it is a shipped procedure carrying its own task rules, with a verdict of `Conforms` (it contradicts no task's Type, Owner Role, graduation criteria, branches, records, or the process's rules) or `Conflicts` naming the process and task. Create a new skill only when the operator confirms none fits; otherwise add a mode to the existing skill. A new skill also declares `roles`, and `group` when it takes one, in its front matter.
- **Process first.** A new or changed skill the review finds in `Conflicts` with a current process is not created or changed here. Name the process and task to the operator and hand the change to `improve-process`, which changes the process first.
- **Graduation.** Every required framework file exists, every `system/` registry is filled from the operator's answers or explicitly confirmed empty, external-system administration the operator chose to finish is recorded, in a no-request run `system/work-layer.md` is `Enabled` and names the repository as `owner/name` and the `Client Issues Project` as `owner/number`, and `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py` exit with zero errors.
- **Configured.** Setup is complete and live operation can start.
- **Mechanism change.** Hand the request to `improve-process` instead of patching it here.
- **Revision needed.** The operator rejects part of a proposed global context, process, or format. Revise that mechanism before continuing down the creation order.
- **Aborted.** The operator cancels before completion. Do not leave a partial unlinted change to be committed.
- Follow creation order for missing framework files: Global Context, Process, Formats, Subtree Agents, Skills, Scripts, then system and client data.
- A system-data edit that does not change a mechanism stays in this skill.
- Interstitial setup reports stay in `tmp/`. Upgrade plans belong in `docs/upgrades/` and are written by `upgrade-app`.

## Inputs

- An optional configuration request. If the operator does not provide one, run the completeness scan.
- Operator email address, asked once if it is not known.
- Target AI environment (`Claude`, `OpenAI`, or `Gemini`) when framework files are missing or the operator is switching vendors.
- The operator's answers for any `None` registry they have not explicitly confirmed as empty.

## Reads

- `docs/build-any-ai-application.md`.
- `process/README.md` and `process/AGENTS.md`, and any lifecycle stage file or process the request names.
- `formats/README.md`, `formats/AGENTS.md`, and the format contract for every `system/` file being edited.
- Root `AGENTS.md` and `formats/system/global-context.md`.
- `system/README.md`, `system/AGENTS.md`, and every governed file in `system/`, including `system/organization.md`.
- `.agents/skills/README.md`, `.agents/skills/AGENTS.md`, `scripts/README.md`, `scripts/AGENTS.md`, `clients/README.md`, and `clients/AGENTS.md`.

## Procedure

1. **Read the contracts.** Read `docs/build-any-ai-application.md` and the Boundaries above before editing. Ask for the operator email if it is unknown.
2. **Route a supplied request.** When the operator supplied a request, list the `system/` files it changes and wait for the operator to confirm that list.
   - If the request changes a process, format, skill, or `scripts/check.py`, stop and hand it to `improve-process`.
   - If it changes users, roles, or assigned clients, follow `setup-user` for that part.
   - If it changes the backlog, follow `add-to-backlog`.
   - If it changes external systems, continue with steps 5 and 6.
   - A supplied request is not held to the work-layer step (step 7).
   - Write only the confirmed system records, then go to step 8.
3. **Scan when no request is supplied.** Check these reserved files: root `AGENTS.md`; `README.md` and `AGENTS.md` in `process/`, `formats/`, `.agents/skills/`, `scripts/`, `clients/`, and `system/`; and every governed file named by `system/README.md`. Run `python3 scripts/check.py` and keep every finding.
4. **Build missing framework files in creation order.** For each missing reserved framework file, interview the operator and write it only after approval at Global Context, Processes, and Formats:
   1. Root `AGENTS.md` under `formats/system/global-context.md`.
   2. Lifecycle stage files the operator defines (for example `sales.md` or `delivery.md`, each holding one or more processes), under `formats/system/process.md`, and `process/README.md`. Every task has a Type and an Owner Role from `system/user-roles.md` (an unattended task's schedule or trigger goes in its skill's front matter, never in `process/`), every process names a supervisor role (for account-management work, such as onboarding, account reviews, or renewals, propose `customer-success-manager` as owner and supervisor when that role is `Active`, since it owns each client account by default), a `## Target Scope`, and a `## Default Cadence`. A Management process goes only in `process/management.md`, with a `## Reporting` recipient and record. Do not recreate process documents for the skills that ship with this template.
   3. Format contracts under `formats/system/`, `formats/clients/`, or `formats/external/`, and `formats/README.md`.
   4. Subtree `AGENTS.md` files.
   5. Skills under `.agents/skills/`, preserving `improve-process`, `setup-client`, `review-question-journal`, and the other base skills in `.agents/skills/README.md`.
   6. `scripts/check.py` checks for every format, then `python3 scripts/setup-scripts.py --env <claude|openai|gemini>`.
   Keep `docs/build-any-ai-application.md` and the base skills. Do not remove them to make a domain-specific repository.
5. **Interview for external systems.** The template ships `system/external-systems.md` with the default stack: Google Workspace Business Standard (`gmail`, `google-calendar`, `google-meet`, `google-drive`, `google-docs-esignature`), Slack Pro (`slack`), GitHub Team (`github`), the organization's password manager (`password-manager`, where shared and client logins live), WordPress (`wordpress`, the Trust Center that `update-legal-documents` publishes to; its administration steps are in that record), and the model provider the agents run on (`claude`, Category `AI`). The records that need no shared setup ship `Active` (`google-calendar`, `google-meet`, `google-drive`, `google-docs-esignature`, `slack`, and `github`); the others ship `Planned`. Start from those records. Walk each `Active` record with the operator: confirm it, which keeps it `Active`, or set it to `Retired` when the deployment does not use it; for a kept record, check each MCP server and tool name in its `## Agent Permissions` against the tool names the agent environment shows (`mcp__<server>__<tool>`) and correct it. Walk each `Planned` record with the operator: confirm it, which keeps it `Planned` for step 6, or set it to `Retired` when the deployment does not use it. When this step retires a record or changes its `## Agent Permissions`, run `python3 scripts/setup-scripts.py --env <vendor>` for the vendor in `AGENTS.md`. For `password-manager`, ask which password manager the organization uses and replace the placeholder `## Display Name` with the vendor the operator names; never ask for, read, or record a login. For `claude`, confirm the model provider of the vendor in `AGENTS.md` -> `## Vendor`; when the vendor is not Claude, set `claude` to `Retired` and record that vendor's model provider as a `Planned` record of Category `AI`. Then ask whether any other AI service (a chat assistant, transcription, or writing tool) receives client material, and record each one as a `Planned` `AI` record. Change a record's `## Coordination Guidance` only on the operator's word. Then ask whether agents should coordinate with any other system, and record each one as below. When `system/external-systems.md` is `None` and the operator has not confirmed that no external system is wanted, ask which systems agents should coordinate with. Examples the operator may name include a work tracker, a CRM, an email system, or a calendar. For each system, record only what the operator supplies: display name, category, purpose, coordination guidance, and, when the operator can describe it, the data mapping. Create a `Planned` record with `## Data Mapping` set to `None` until supplied. Do not invent a URL or a setup step.
6. **Walk shared administration.** For each `Planned` system, walk the operator through the shared installation or administration required before any user connects. Write those steps into `## System Administration`, the per-user connection steps into `## User Connection`, and the service-specific and role-specific steps each user completes into `## User Setup` (`Step | Roles | Check | Fills`), in the operator's words. Then interview for `## Data Mapping` in detail: which repository data objects (by format identifier and field) become which external concepts, which external concepts come back and where they land, the link key, which side is authoritative, and when the mapping applies. Record it in the operator's words and leave `None` for anything not yet supplied. Then confirm `## Agent Permissions` under the rules in `formats/system/external-systems.md`: the grants the record's Coordination Guidance needs, each MCP server and tool name checked against the tool names the agent environment shows (`mcp__<server>__<tool>`) and corrected, `None` where no connector is used, and always `None` for `password-manager`. Set `## Status` to `Active` only when the operator says the shared setup is finished, and set an `AI` record `Active` only when the operator also confirms the vendor and model provider review in `system/legal/ai-usage-policy.md` Section 10 is done. Whenever this step adds a system, changes a record's `## Agent Permissions`, or changes its `## Status`, run `python3 scripts/setup-scripts.py --env <vendor>` for the vendor in `AGENTS.md` so the vendor's permission settings (`.claude/settings.json` for Claude) change in the same change. If the operator defers a step, leave the system `Planned` and record the remaining step. Never write a secret. Per-user connections belong to `setup-my-account`, not this step.
7. **Enable the work layer.** In a no-request run, set `## Status` in `system/work-layer.md` to `Enabled` and `## Repository` to the deployment's GitHub repository as `owner/name`. Offer the repository named by `git remote get-url origin` and use the one the operator confirms. Then have the operator create, or confirm, the GitHub Project named `Client Issues` with the fields `Client`, `Kind`, `Area`, and `Default` (text), `Due` (date), and `Status` (single select: `Open`, `Waiting on Client`, `Closed`), and set `## Client Issues Project` to it as `owner/number`. Client issues live only there, so client work cannot start until it is named. GitHub Team licenses are guaranteed, so this step is not deferred: the run does not graduate until it is done.
8. **Offer the optional catalog.** The product catalog in `system/products/` is optional (`formats/system/product.md`). When the operator sells a fixed set of products and the catalog is empty, offer to record it, then run `update-product` for each product. Write a product only on confirmation, and never record a client name or negotiated price in it.
9. **Record the organization.** When `system/organization.md` still holds `None` fields, ask the operator for the operating entity's legal name, entity type, formation jurisdiction, public domain, legal, support, security, and billing emails, and support time zone, following `update-legal-documents` (`edit` mode, organization details), or record the operator's word that they stay `None` for now. These are the only placeholders the standard legal documents in `system/legal/` use. Changing the legal documents themselves belongs to `update-legal-documents`, not this skill.
10. **Complete empty system registries.** Treat a `None` body as incomplete until the operator either supplies records or explicitly confirms that the registry stays empty. Do not leave users and roles unconfirmed: ask for at least one role and one person. Keep roles few and well defined: a role is a group of people who do the same work, not a job title, so do not create a role per title, and before adding a role ask whether an existing one already covers the work. If the operator defers both, leave the registries `None` and record that deferral in the setup report. The backlog and the question journal may stay `None` after an explicit confirmation.
11. **Keep the practice clients current.** When this run adds a domain process, add or update the fictional practice clients in `clients/practice-*/` (and their issue seeds in `scripts/practice-issues/`) so `train-me practice` can exercise every role's skills on that process, following `clients/AGENTS.md`: clearly fictional, `example.com` contacts, never a real client's data.
12. **Verify and report.** Update `updated` and `updated_by` on every system file touched. Run `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py`. Fix every error. Write `tmp/setup-application-report.md` with the files written, the registries confirmed empty, and any deferred item.

## Writes

- The `system/` records the request or the scan changed, including `system/work-layer.md` when the work layer is enabled.
- Missing reserved framework files when the scan finds them absent: root `AGENTS.md`, lifecycle stage files, format contracts, subtree `AGENTS.md` files, skills, `scripts/check.py`, and the directory inventories.
- Vendor skill links and the vendor's agent permission settings (`.claude/settings.json` for Claude) through `scripts/setup-scripts.py`.
- `tmp/setup-application-report.md`.

## Stops when

The supplied request has been applied to the confirmed `system/` files, or the no-request scan has created every missing reserved file, the operator has either filled or explicitly confirmed each required registry, and `system/work-layer.md` is `Enabled` with the repository and the `Client Issues Project` named. External-system administration the operator chose to finish is recorded. `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py` pass with zero errors, and `tmp/setup-application-report.md` is written. The operator reviews the diff and commits.

## Never

- Never store a credential, token, password, or unredacted payment number.
- Never invent a business rule, external-system URL, or setup step the operator did not supply.
- Never delete a system record. Retire an external system by status.
- Never edit the vendor's permission settings by hand, and never set an `AI` record `Active` without the operator's confirmation that the Section 10 review is done.
- Never apply a process, format, skill, or checker change inside this skill. Hand that change to `improve-process`.
- Never create a skill that conflicts with a current process; the process comes first.
- Never remove `improve-process`, `setup-client`, or `docs/build-any-ai-application.md`.
- Never write the setup report outside `tmp/`.
