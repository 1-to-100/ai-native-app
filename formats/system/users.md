# Format: system/users (version 4)

## Purpose

The directory of people who use this application. Each record identifies one person by email and maps that person to one or more operational roles in priority order and, optionally, to the clients that person works on, so an agent knows who is acting, what role context to apply, and which client folders that person may serve.

## Location

`system/users.md`. One repository-wide registry.

## Header

The system header defined in `formats/README.md`: `title`, `format`, `format_version`, `created`, `created_by`, `updated`, and `updated_by`, with no `client` key. `format` is `system/users` and `format_version` is `4`.

## Body

When nobody is recorded yet, the body is the single line `None`. Otherwise each record is one `#` heading whose text is the person's email address, with these `##` sections in order:

```markdown
# person@example.com
## Name
The person's name as the operator supplied it.

## Roles
A bullet list of at least one role, `- <role-slug>`, each the exact `#` heading of a record in `system/user-roles.md`, in priority order and without repeats. The first is the user's primary role.

## Assigned Clients
The single line `None`, or a bullet list with one client slug per line, each matching a folder under `clients/`. The list is the user's access to those clients.

## Booking Links
Exactly three bullets in this order: `- 15: <url>`, `- 30: <url>`, and `- 60: <url>`, each the user's Google Calendar appointment booking page of that many minutes, or `None` for that length. `setup-user` writes `None` for all three; `setup-my-account` fills them.

## Status
A Display Name from User Statuses (`Active` or `Retired`).

## Notes
Operational context that is not a secret, or `None`.
```

## Rules

- The record heading is the person's email address and is unique in this file.
- `## Roles` names role headings, not display names. A user holds every role in the list; the first is their primary role.
- The primary role leads wherever one role is shown first: `train-me`, `list-my-skills`, and `find-next-steps` start with it, and reporting that names one role per user (the backlog owner's role label in `scripts/sync-github.py`) uses it. Everything a role is due, such as stage offers, `## User Setup` steps, scheduled duties, and the skills a user can use, reaches the user for every role they hold. The order never decides who owns a stage or a client issue.
- A person who does the work of two roles holds both; the list is not a list of job titles. A role is added to or removed from the list through `setup-user`.
- An `Active` user holds only `Active` roles. A `Retired` user keeps its last list and is not deleted.
- Migration from version 3: a record's `## Primary Role` value becomes a one-bullet `## Roles` (`- <that role heading>`).
- `## Assigned Clients` is routing metadata only: client slugs and nothing else about those clients. A slug appears at most once per user.
- A user serves a client in the roles they hold. A client's `## Team` in `client.md` may name the user who serves it in a role (`formats/clients/client.md`); it never grants access. A user with `None` assigned clients has no client access.
- Retiring a user is done through `remove-user`, which also sets that user's `## Assigned Clients` to `None`, removes the user from every client's `## Team`, hands over owned external systems and in-flight work, and has the operator confirm the user's external accounts are removed. Archiving a client removes its slug from every user's list.
- `## Booking Links` are public booking page URLs, never a credential. Only Google Calendar appointment booking pages are allowed (`https://calendar.app.google/...` or `https://calendar.google.com/calendar/appointments/...`), the default in `system/external-systems.md`.
- This file stores no password, token, recovery code, or other credential.
- Header emails may exist before the first user row is interviewed. Once this registry has any record, new `updated_by` values on system files should be an email in this file.

## Vocabularies

User Statuses:

| Display Name | Meaning |
| --- | --- |
| Active | The person currently uses the application and may be assigned clients. |
| Retired | The person no longer uses the application. Historical rows remain. |

## Checks

- System header with `format: system/users` and `format_version: 4`.
- The body is `None`, or every `#` heading is a unique email address and contains `## Name`, `## Roles`, `## Assigned Clients`, `## Booking Links`, `## Status`, and `## Notes` in that order.
- `## Name` is not `None`. `## Status` is a User Status Display Name.
- `## Roles` is a bullet list of at least one role, with no repeats, each exactly matching a heading in `system/user-roles.md`. An `Active` user holds no `Retired` role.
- `## Assigned Clients` is `None` or a bullet list of unique, lowercase kebab-case slugs, each resolving to `clients/<slug>/`. A `Retired` user has `None`.
- `## Booking Links` holds the three bullets `- 15:`, `- 30:`, and `- 60:` in order, each a Google Calendar booking page URL or `None`; any other value is an error. An `Active` user who holds a role in the `Roles` of a `## User Setup` step that `Fills` `Booking Links` (in a system that is not `Retired`) gets a warning for each `None` link.
- No record contains a credential-like value (`password`, `api_key`, `secret`, `token`, or a private-key block).
