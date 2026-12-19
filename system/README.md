# System — inventory

Repository-wide records that are shared across the application live here. Client business facts stay in `clients/<slug>/`. The rules for this directory live in `system/AGENTS.md`.

| Record | Format | Holds |
| --- | --- | --- |
| [`users.md`](users.md) | `system/users` | People who use the application, by email, with the roles each person holds in priority order (the first is the primary role). |
| [`user-roles.md`](user-roles.md) | `system/user-roles` | Operational roles (groups of people who do the same work, kept few), the processes each role takes part in, and the tasks that role takes on. Process stages name these roles as owners and supervisors. |
| [`external-systems.md`](external-systems.md) | `system/external-systems` | External systems agents coordinate with, plus shared setup, the data mapping between application data and the system's concepts, and per-user connection guidance. Ships the default stack (Google Workspace Business Standard, Slack Pro, GitHub Team, the organization's password manager, WordPress, and the model provider as an `AI` record) with the records that need no shared setup (Google Calendar, Meet, Drive, and eSignature, Slack, and GitHub) `Active` and the rest `Planned`, each naming the one default tool for each action, and each record's `## Agent Permissions`, from which `scripts/setup-scripts.py` writes the agent permission settings. |
| [`organization.md`](organization.md) | `system/organization` | The identity of the organization operating the application: legal name, entity type, formation jurisdiction, public domain, notice addresses, and support time zone. These are the only placeholders the legal documents use. |
| [`application-backlog.md`](application-backlog.md) | `system/application-backlog` | Application changes and enhancements to implement later. |
| [`source-backlog-reviews.md`](source-backlog-reviews.md) | `system/source-backlog-reviews` | Reviews of another application's backlog and the verdict on each of its rows, so a later review offers only new, changed, or deferred rows. |
| [`management-checklist.md`](management-checklist.md) | `system/management-checklist` | The log of completed management reviews, from which due and completed reviews are computed. |
| [`work-layer.md`](work-layer.md) | `system/work-layer` | What lives in repository files and what lives in GitHub issues, the issue types and content rules, and whether the GitHub sync is enabled. |
| [`proactive-runs.md`](proactive-runs.md) | `system/proactive-runs` | The log of skills that ran on a schedule or trigger, how a person judged each result, and which stages are eligible to run proactively. |
| [`question-journal.md`](question-journal.md) | `system/question-journal` | Operator questions that a skill did not already require, and the change that absorbed each one. |

[`products/`](products/README.md) (format `system/product`) is the optional product catalog: one file per product the organization sells, listed in `products/README.md`. Products are added, edited, and retired by a System Administrator through `update-product`; a retired product moves to `archive/products/`. Each product's Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are published as its Trust Center terms page by `update-legal-documents` `publish` mode.

[`legal/`](legal/README.md) (format `system/legal-document`) is the organization's standard legal document set: the Master Subscription Agreement that governs every client's purchases, the policies it incorporates, and an internal guide, listed with each document's role and status in `legal/README.md`. `update-legal-documents` changes them; a document is never deleted.

## Adding a record

Add a format contract under `formats/system/` first, then add the data file here and a row in the table above in the same change. Update `scripts/check.py` so the new file is required and validated. Run `python3 scripts/check.py`.
