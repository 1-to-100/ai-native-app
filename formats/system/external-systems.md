# Format: system/external-systems (version 10)

## Purpose

The list of external systems this application coordinates with, such as a work tracker, CRM, email system, or calendar. Each record says what the system is for and how agents should coordinate with it. It does not store credentials or per-user grants. The template ships a minimum default stack: Google Workspace Business Standard (Gmail, Google Calendar, Google Meet, Google Drive, and Google Docs eSignature), Slack Pro, GitHub Team, the organization's password manager, WordPress for the Trust Center, and the model provider the agents run on (`claude`, Category `AI`). Each record's `## Agent Permissions` names the agent tool and command grants it needs, from which `scripts/setup-scripts.py` writes the target AI vendor's permission settings. Each record's `## Coordination Guidance` names the one default tool for each action, so agents do not improvise how to send email, schedule, request a signature, take notes, track work, or keep a login.

## Location

`system/external-systems.md`. One repository-wide registry.

## Header

The system header defined in `formats/README.md` with `format: system/external-systems` and `format_version: 10`. No `client` key.

## Body

When no external system is recorded yet, the body is the single line `None`. Otherwise each record uses a lowercase kebab-case `#` heading and these `##` sections in order:

```markdown
# jira
## Display Name
The product or service name.

## Category
A Display Name from System Categories.

## Status
A Display Name from System Statuses (`Planned`, `Active`, or `Retired`).

## Purpose
Why agents in this application coordinate with this system.

## Coordination Guidance
How an agent should use the system: what belongs there, what stays in this repository, and any boundary the operator stated. Write `None` until the operator supplies it.

## Data Mapping
How the data objects of this application map into the concepts of this external system, and back. Any length; `###` headings, tables, and bullets are allowed inside this section. Write it in high detail, and cover both directions:
- **Repository to system.** For each system or client data object that crosses the boundary, name the source (a format identifier and its section, field, table column, or vocabulary, such as `clients/process-runs` `# In Flight`), the external concept it becomes (object type, field, status, label, folder, and so on), and how each field and vocabulary value translates.
- **System to repository.** For each external concept the application reads back, name the repository destination the same way and how each external value translates into a repository value.
- **Identity and links.** The key that ties one repository record to one external record (for example an `APP-NNNN` or `#` identifier held in an external field, or an external ID held in a named repository field), and where that key is stored.
- **Authority and timing.** Which side wins for each mapped concept on conflict, and when the mapping is applied (on a stage graduation, on request, or on a schedule).
- **Unmapped concepts.** Repository concepts with no external counterpart, and external concepts the application ignores.
Mappings are written by format field, never by client value: client facts are not copied into this file. Write `None` until the operator supplies it. Never include a secret value.

## System Administration
The shared installation or administration steps required before any user can connect, such as installing an integration, approving an app, or choosing a workspace. Write `None` until those steps are known. Never include a secret value.

## User Connection
How one user connects their own account and permissions in the agent environment. `setup-my-account` follows this guidance. Write `None` until the operator supplies it. Never include a secret value.

## Agent Permissions
The agent tool and command grants this system needs in the agent environment, as vendor-neutral bullets, or `None`:
- MCP server: Gmail; tools: search_threads, create_draft
- MCP server: Example_Server
- Command: `gh issue view`
- Web fetch: docs.example.com
- Web search

## User Setup
The service-specific and role-specific steps each user completes in this system after connecting, as a table, or `None` when there are none:

| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| What the user does, in one sentence. | `All`, or comma-separated `Active` role slugs from `system/user-roles.md`. | How the user or agent sees the step is done. | The `##` field of `system/users.md` the step's result fills, or `—`. |

`setup-my-account` walks a user through every step whose Roles include any role they hold, each step once. Never include a secret value.

## Owner
The email heading of a user in `system/users.md` who owns the shared setup, or `None`.
```

## Rules

- `## Agent Permissions` entries are one of four kinds, one per bullet:
  - `MCP server: <server>` grants every tool of that connector; `MCP server: <server>; tools: <tool>, <tool>` grants only the named tools. Server and tool names are written exactly as the agent environment exposes them (letters, digits, `_`, and `-`).
  - ``Command: `<prefix>` `` grants shell commands that start with the prefix. A prefix holds no shell metacharacter (`;`, `&`, `|`, `$`, backtick, `<`, `>`, parentheses, braces), never starts with a command that prints the environment or a file (`env`, `printenv`, `set`, `export`, `declare`, `typeset`, `echo`, `printf`, `cat`, `less`, `more`, `head`, `tail`) or with a password-manager command line (`op`, `bw`, `lpass`, `keeper`, `dcli`), may start with an interpreter (a shell or language runtime such as `python`, `python3`, `node`, `bash`, `sh`, `zsh`, `ruby`, `perl`, and similar) only when its next word is a repository script path, a relative path inside the repository such as `python3 scripts/client-issues.py`, so a bare interpreter or one given a module or inline code is refused. `sudo`, `eval`, `exec`, `xargs`, `env`, and the inline-code flags `-c`, `-e`, `--eval`, and `--command` are refused anywhere in the prefix.
  - `Web fetch: <host>` grants fetching pages from one exact host.
  - `Web search` grants web search.
- Grant only what the system's Coordination Guidance needs. Prefer named tools that read or draft; leave a tool that sends, shares, publishes, or deletes on its permission prompt. No entry may read a credential, and the `password-manager` record's `## Agent Permissions` is always `None`.
- `scripts/setup-scripts.py --env <vendor>` writes the permission settings of the vendor `AGENTS.md` -> `## Vendor` names, and only that vendor's (for Claude, `.claude/settings.json`): the allow list is the union of the `Active` records' entries, plus any allow entry that is not registry-owned, and the deny list holds the fixed entries in `scripts/check.py` that stop the agent printing the environment or a secret. A `Planned` or `Retired` record contributes nothing. For Claude, an entry maps to `mcp__<server>`, `mcp__<server>__<tool>`, `Bash(<prefix>:*)`, `WebFetch(domain:<host>)`, or `WebSearch`; every `mcp__`, `WebFetch`, and `WebSearch` entry, and every entry a record maps to, is registry-owned. Settings for OpenAI and Gemini are not built yet.
- A change that adds a system, changes a record's `## Agent Permissions`, or changes its `## Status` reruns the script and updates the vendor's settings file in the same change. The grant removes the permission prompt for the whole repository; it does not connect anyone's account, which each user still does through `setup-my-account`.
- Category `AI` registers every service that receives client material to generate or process it. Agents send client material only to an `Active` `AI` record. The template ships a `claude` record (`Planned`, Agent Permissions `None`) for the model provider; `setup-application` confirms it, or retires it and records the provider of the chosen vendor, and sets an `AI` record `Active` only when the operator confirms the review `system/legal/ai-usage-policy.md` Section 10 requires is done.
- The template ships the default stack with `## Data Mapping`, `## System Administration`, `## User Connection`, and `## Owner` set to `None`, and with `## User Setup` and `## Agent Permissions` drafted for the default stack (`None` where the agent environment has no connector for the system). The records that need no shared setup ship `Active`: `google-calendar`, `google-meet`, `google-drive`, `google-docs-esignature`, `slack`, and `github`. The records that need shared setup or an operator confirmation first ship `Planned`: `gmail` (its role addresses are created as Google Groups), `password-manager` (the vendor is chosen), `wordpress` (the site, publishing user, and Application Password), and `claude` (the Section 10 review). `setup-application` starts from them: the operator confirms each one (keeping an `Active` one, and activating a `Planned` one once its shared setup is done), retires one the deployment does not use, or adds another system. Drafted MCP server names are the ones one agent environment exposes; before a record becomes `Active`, and for each record that ships `Active`, `setup-application` confirms each server name against the tool names the deployment's agent environment shows (`mcp__<server>__<tool>`) and corrects it.
- The `password-manager` record (Category `Identity`) ships with a placeholder `## Display Name` that `setup-application` replaces with the vendor the operator chooses. Shared and client logins live only there, kept per client. No record names a login, a vault item, or a credential-like value, and no record gives the agent a connector, CLI, or other access to the password manager.
- `setup-application` records the systems the operator wants and completes `## System Administration` for shared setup.
- `setup-application` interviews the operator for `## Data Mapping` when it records a system, and refines it whenever the operator describes a new mapped concept. The mapping names formats and fields exactly, so a format change that renames a mapped field also updates this section.
- `setup-user` and `remove-user` use `## Purpose`, `## Coordination Guidance`, and `## User Connection` to decide which accounts a user needs or no longer needs.
- `setup-my-account` follows `## User Connection` and `## User Setup` for one person, writes only what a step's `Fills` names into that person's record in `system/users.md`, and never writes tokens, passwords, or API keys anywhere.
- `## User Setup` steps are written by `setup-application` or `improve-process`; a step that fills a `system/users.md` field requires that field to exist in `formats/system/users.md`.
- A `Retired` system stays in the file. Agents do not start new coordination with it.
- Client-specific account identifiers, if a domain later needs them, belong in a client format. They are not copied here.

## Vocabularies

System Categories:

| Display Name | Meaning |
| --- | --- |
| Work Management | Trackers and project systems such as Jira or Asana. |
| CRM | Customer or pipeline systems such as Salesforce. |
| Email | Email sending, receiving, or mailbox systems. |
| Calendar | Calendar and scheduling systems. |
| Files | External file or document stores. |
| Analytics | Measurement or reporting systems. |
| Identity | Login, directory, or single-sign-on systems. |
| Messaging | Team chat and channel systems such as Slack. |
| Meetings | Video meeting, recording, and meeting-notes systems such as Google Meet. |
| Signatures | Electronic signature systems such as Google Docs eSignature. |
| AI | A service that receives client material to generate or process it, such as the model provider the agents run on. |
| Other | A system that fits none of the categories above. |

System Statuses:

| Display Name | Meaning |
| --- | --- |
| Planned | The operator wants coordination, and shared setup is not finished. |
| Active | Shared setup is complete enough for user connections and agent coordination. |
| Retired | The application no longer coordinates with this system. |

## Checks

- System header with `format: system/external-systems` and `format_version: 10`.
- The body is `None`, or every `#` heading is a unique lowercase kebab-case slug and contains `## Display Name`, `## Category`, `## Status`, `## Purpose`, `## Coordination Guidance`, `## Data Mapping`, `## System Administration`, `## User Connection`, `## Agent Permissions`, `## User Setup`, and `## Owner` in that order.
- `## Display Name` and `## Purpose` are not `None`. `## Category` and `## Status` match their vocabularies.
- `## Owner` is `None` or an email heading in `system/users.md`.
- `## User Setup` is `None` or a table with exactly the columns `Step | Roles | Check | Fills`. `Step` and `Check` are not empty. `Roles` is `All` or comma-separated role slugs that each resolve to an `Active` role in `system/user-roles.md`. `Fills` is `—` or a `##` field of `formats/system/users.md` (today only `Booking Links`).
- `## Agent Permissions` is `None` or bullets that each match one of the four entry kinds and their naming and prefix rules, with no duplicate. The `password-manager` record's is `None`.
- When `AGENTS.md` -> `## Vendor` is `Claude`, `.claude/settings.json` exists, is valid JSON, its `permissions.allow` holds every entry the `Active` records require and no registry-owned entry beyond them (so a grant left from a `Planned` or `Retired` record is an error), and its `permissions.deny` holds every fixed deny entry. For `OpenAI` or `Gemini`, an `Active` record with Agent Permissions is a warning that the settings are not built.
- No section contains a credential-like value (`password`, `api_key`, `secret`, `token`, or a private-key block).
