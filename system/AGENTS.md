# AGENTS.md — system/

This directory holds application-wide data shared across the repository. Every governed file here conforms to a contract in `formats/system/`.

- `system/` may store people, roles, external-system guidance, the optional product catalog (`system/products/`), the application backlog, the source backlog reviews log, the management checklist, the work layer record (what lives in GitHub issues), the proactive runs log, and the question journal.
- Roles are groups of people who do the same work, not job titles. Fewer, well-defined roles are better: the application does not need a role for every title, and a new role is added only when no existing role can own the work. A role slug is what a process stage's `#### Owner` and a process's `## Supervisor Role` name.
- `system/users.md` may store, in each user's `## Assigned Clients`, client slugs as routing metadata. It must not store client business facts, commercial terms, contacts, deliverables, order forms, contracted products, decisions, or comparisons between clients.
- An agent doing client-specific work may read `system/users.md`, `system/user-roles.md`, and `system/external-systems.md`, and only the assigned-client entries that equal the client being served. It does not read or recite other client slugs from a user record.
- `system/products/<slug>.md` describes one product the organization sells, in general. It names no client and holds no price negotiated for one client. A product file is never deleted: a retired one moves to `archive/products/`.
- Client-specific work never writes a client fact into `system/`.
- Users, roles, backlog items, and journal rows are not deleted. Retire a user (through `remove-user`) or role, remove an assigned client, or close a backlog or journal row.
- Never store a credential, API key, token, password, or unredacted payment number in this directory. External-system guidance names the setup step, not the secret. An external system's `## Data Mapping` maps data objects by format field and never carries a client fact.
- `updated` and `updated_by` change on every edit to a governed file here. `created_by` and `updated_by` are the human operator's email.
- Run `python3 scripts/check.py` after any edit here.
