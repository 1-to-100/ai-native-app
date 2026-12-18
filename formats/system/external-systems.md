# Format: system/external-systems (version 7)

## Purpose

The list of external systems this application coordinates with, such as a work tracker, CRM, email system, or calendar. Each record says what the system is for and how agents should coordinate with it. It does not store credentials or per-user grants. The template ships a minimum default stack: Google Workspace Business Standard (Gmail, Google Calendar, Google Meet, Google Drive, and Google Docs eSignature), Slack Pro, GitHub Team, and the organization's password manager. Each record's `## Coordination Guidance` names the one default tool for each action, so agents do not improvise how to send email, schedule, request a signature, take notes, track work, or keep a login.

## Location

`system/external-systems.md`. One repository-wide registry.

## Header

The system header defined in `formats/README.md` with `format: system/external-systems` and `format_version: 7`. No `client` key.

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

- The template ships the default stack as `Planned` records with `## Data Mapping`, `## System Administration`, `## User Connection`, and `## Owner` set to `None`, and with `## User Setup` drafted for the default stack. `setup-application` starts from them: the operator confirms each one (and later activates it), retires one the deployment does not use, or adds another system.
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
| Other | A system that fits none of the categories above. |

System Statuses:

| Display Name | Meaning |
| --- | --- |
| Planned | The operator wants coordination, and shared setup is not finished. |
| Active | Shared setup is complete enough for user connections and agent coordination. |
| Retired | The application no longer coordinates with this system. |

## Checks

- System header with `format: system/external-systems` and `format_version: 7`.
- The body is `None`, or every `#` heading is a unique lowercase kebab-case slug and contains `## Display Name`, `## Category`, `## Status`, `## Purpose`, `## Coordination Guidance`, `## Data Mapping`, `## System Administration`, `## User Connection`, `## User Setup`, and `## Owner` in that order.
- `## Display Name` and `## Purpose` are not `None`. `## Category` and `## Status` match their vocabularies.
- `## Owner` is `None` or an email heading in `system/users.md`.
- `## User Setup` is `None` or a table with exactly the columns `Step | Roles | Check | Fills`. `Step` and `Check` are not empty. `Roles` is `All` or comma-separated role slugs that each resolve to an `Active` role in `system/user-roles.md`. `Fills` is `—` or a `##` field of `formats/system/users.md` (today only `Booking Links`).
- No section contains a credential-like value (`password`, `api_key`, `secret`, `token`, or a private-key block).
