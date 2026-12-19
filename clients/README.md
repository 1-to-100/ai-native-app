# Clients — inventory

Each client (or primary business entity) has one isolated folder under `clients/<slug>/`, where `<slug>` is lowercase kebab-case. Every client folder contains `client.md`, `process-runs.md`, and `decision-log.md`, and holds `contracted-products.md`, with the signed order form PDFs in `order-forms/`, once the client has signed an order form, all governed by `formats/clients/`. A client's issues live in GitHub, in the `Client Issues` project (`system/work-layer.md`), not in the folder.

`client.md` → `## Owner Role` names the role that owns the account (`customer-success-manager` by default), never a person, and only a role that can run both `update-client-owner` and `update-client-engagement`; the account owner is the user named for that role in the optional `## Team`, or else the one `Active` user assigned to the client who holds that role.

Use the `setup-client` skill (`/setup-client`) to onboard a new client folder from whatever information you have; it interviews you for the rest. Never create a client folder by hand outside `setup-client`. Use `/update-client-engagement` to pause, resume, or exit a client; an exit archives the folder and its row below becomes `Archived`. Rows with Status `Practice` are fictional practice clients for `/train-me practice`, under the reserved `practice-` slug prefix: never assign them to a user, and reset them with `/train-me practice reset`. They are the exception to the `setup-client` rule: `setup-application` or `improve-process` adds or updates them when the application adds processes. Their issues stay in a local store and never reach GitHub. Use `/report-client-status <slug>` to see what is in flight for a client, and `/find-next-steps` to pick up the steps that match your role.

| Client Slug | Name | Status |
| --- | --- | --- |
| `practice-established-client` | Practice Established Client (fictional) | Practice |
| `practice-new-client` | Practice New Client (fictional) | Practice |
| `practice-internal-work` | Practice Internal Work (fictional) | Practice |
