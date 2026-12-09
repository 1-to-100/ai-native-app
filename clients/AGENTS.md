# AGENTS.md — clients/

One folder per client or primary entity, named by its slug (lowercase kebab-case). Required filenames are `client.md`, `process-runs.md`, and `decision-log.md`. `contracted-products.md` is optional, with the signed order form PDFs beside it in `order-forms/`. They conform to `formats/clients/client.md`, `formats/clients/process-runs.md`, `formats/clients/decision-log.md`, and `formats/clients/contracted-products.md`. A client's issues are not files here: they live in GitHub (`system/work-layer.md`).

- A client folder references only itself and shared repository catalogs. Never link, copy, or compare across client folders.
- `client.md` is the authoritative source for client identity and business overview. Read it first, and do not restate those values in another document.
- `client.md` → `## Owner Role` names the role that owns the account, never a person. The account owner is the one `Active` user whose `## Assigned Clients` names the client and whose primary role is that role; `customer-success-manager` is the default. A client issue's owning role defaults to it.
- A signed order form exists here only as its PDF in `order-forms/`, stored exactly as signed and never edited, renamed, or deleted. There is no Markdown copy of an order form.
- `contracted-products.md` (when present) is the single authority for the products the client is owed, each line traced to its signed PDF. Only `update-contracted-products` changes it, from a signed PDF. Skills that check delivery read it directly. Do not restate those values elsewhere.
- `client.md` is the only place contact details appear.
- `process-runs.md` tracks every run of a process from `process/` for this client in `# In Flight`, with its current stage and responsible party; a run moves to `# Completed` when it reaches a terminal path.
- Client issues live only in GitHub, added to the `Client Issues` project, and are opened, listed, updated, and closed only through `scripts/client-issues.py`. Each is a `Gap` (a missing or conflicting fact), a `Client Issue` (a material issue the client raised), or a `Client Ask` (something we need from the client, with a due date, a default, and one reminder). Closing one writes its answer into the document its Area names and, when it passes the significance test, appends one row to `decision-log.md` whose `Source` is `issue #<n>`.
- What is worth opening as a client issue, and which Kind it takes, follows the materiality rule in `formats/system/work-layer.md` (`## Rules`).
- Client work needs the work layer `Enabled` (`system/work-layer.md`). Work on one client lists issues by `client:<slug>` only and never reads, cites, compares, or copies another client's issues, even though the `Client Issues` project shows every client.
- `find-next-steps` takes an in-flight step on for a user and advances it. `report-client-status` reads `process-runs.md` and the client's issues and writes nothing.
- `decision-log.md` is the only decisions table for the client. Rows are append-only. Before asking the operator a question during client work, read this log and proceed on a decision that already answers it.
- Client-specific work may read `system/users.md`, `system/user-roles.md`, `system/external-systems.md`, and the `## Assigned Clients` of users, for this client slug only. It does not read or recite other clients' slugs from a user record and does not write client facts into `system/`.
- A client who leaves is retired by moving the entire folder to `archive/<slug>/` at the repository root with a one-line `ARCHIVED.md` inside giving the date and reason. Nothing is deleted. The slug is removed from every user's `## Assigned Clients`.
- Run `python3 scripts/check.py <slug>` before committing any change under a client folder.
