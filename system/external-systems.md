---
title: External Systems
format: system/external-systems
format_version: 10
created: 2026-10-22
created_by: springer@1to100.com
updated: 2026-12-19
updated_by: springer@1to100.com
---

# gmail
## Display Name
Gmail (Google Workspace Business Standard)

## Category
Email

## Status
Planned

## Purpose
The default system for email. Agents send, reply to, and forward client and internal email through Gmail rather than any other mail tool.

## Coordination Guidance
- Send email: Gmail is the one default. Draft the message first, and send it only after a person approves the draft.
- Reply and forward inside the existing Gmail thread so the conversation stays in one place.
- File each client thread under that client's own Gmail label.
- Use Google Groups for role-based mailing lists and shared inboxes.
- A decision, commitment, or fact that arrives by email is recorded back in the repository record it belongs to. The email is not the record.
- Meeting invitations go through Google Calendar, and signature requests through Google Docs eSignature, not as email text.
- Booking footer: every Gmail draft the system writes to someone outside the organization ends, as its last line after the sign-off, with `Book time: 15 | 30 | Hour`. Each label links to the sender's own `## Booking Links` in `system/users.md` (`15`, `30`, and `Hour` for `60`). In plain text the line reads `Book time: 15 min <url> | 30 min <url> | 1 hour <url>`. A length with no link is left out; when the sender has no link at all, there is no footer. Internal email, and a draft written for the client to send, get no footer. The links are always the sender's own, and a booking link is never a credential.
- Meeting length: when a draft offers a meeting, pick 15, 30, or 60 minutes for the moment (15 for a quick confirmation, 30 for a working session or review, 60 for planning or a handover), link that one booking page in the body, and tell the user the length chosen and why, so they can switch it before sending.
- Order forms: `setup-order-form` drafts the cover email for a form sent for eSignature as a Gmail draft. The user reviews and sends it; the agent never sends it.
- Attached wording: a draft says a file is attached only when the file is attached to that draft. With no attachment, it links the Drive file, or the client's Drive folder, where a link exists, and otherwise names no file as enclosed.
- Refused attachment: when attaching a file to a draft is refused because the file was given as a file reference (the app running the session refuses it before it reaches Gmail), retry once with the file inline if it is at most 20 MB. When that retry is refused, or the file is larger, do not retry by another route and do not stop: save the draft anyway, with whatever Drive file or folder link exists and no wording that a file is attached, and tell the user the file not attached, its local path, and the Drive folder and file name it belongs in (the `google-drive` record), so they attach or upload it by hand before sending. The hand-off holds no credential, price, or payment detail, and names only the client the draft is for.

## Data Mapping
None

## System Administration
- Create the four role addresses as Google Groups in Google Workspace: legal@graviten.ai, support@graviten.ai, security@graviten.ai, and billing@graviten.ai. Each one delivers to the people who handle that work. These are the addresses the published legal documents give customers.

## User Connection
None

## Agent Permissions
- MCP server: Gmail; tools: search_threads, get_thread, get_message, download_gmail_attachment, list_drafts, get_draft, create_draft, update_draft, list_labels, create_label, label_thread, unlabel_thread, label_message, unlabel_message

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Create a Gmail label for each assigned client and file that client's existing threads under it. | All | Each assigned client has its own label. | — |
| Add the booking footer to the Gmail signature: the last line is the booking footer from Coordination Guidance (Book time, then the labels 15, 30, and Hour), each label linked to your own booking page from `## Booking Links`, leaving out a length you have no page for. | sales, customer-success-manager, onboarding | A new message's signature ends with the footer and each label opens your booking page. | — |

## Owner
None

# google-calendar
## Display Name
Google Calendar (Google Workspace Business Standard)

## Category
Calendar

## Status
Active

## Purpose
The default system for scheduling. Agents book meetings and give out appointment request links through Google Calendar.

## Coordination Guidance
- Schedule an appointment: Google Calendar is the one default. Check free and busy time across attendees, create the event with a Google Meet link, and send the invitation from Calendar rather than as email text.
- Appointment request links: use a Google Calendar appointment booking page instead of trading times by email. Each user's 15, 30, and 60 minute pages are recorded in `system/users.md` `## Booking Links`.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Set working hours and the time zone in Calendar settings. | All | Calendar settings show working hours in the user's time zone. | — |
| Create three appointment booking pages of 15, 30, and 60 minutes, each adding a Google Meet link. | sales, customer-success-manager, onboarding | Each page opens and offers slots. | Booking Links |

## Owner
None

# google-meet
## Display Name
Google Meet (Google Workspace Business Standard)

## Category
Meetings

## Status
Active

## Purpose
The default system for video meetings and meeting notes.

## Coordination Guidance
- Video meetings: Google Meet is the one default.
- Notetaking: Google Meet is the one default. Use Gemini "Take notes for me", with the meeting's recording and transcript.
- Summaries, decisions, and action items from the meeting notes are recorded back in the repository record they belong to. A decision that exists only in a transcript does not exist.
- Notes, recordings, and transcripts are linked, not copied, from the repository.
- After a call: `process-meeting-notes` is the route that carries a call's outcomes out of its transcript. It drafts the follow-up in Gmail and hands asks, gaps, and issues to `review-open-issues` `log`, with decision rows for what passes the significance test.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Turn on Gemini "Take notes for me" with recording and transcript by default. | All | A test meeting offers notes by default. | — |

## Owner
None

# google-drive
## Display Name
Google Drive, Docs, Sheets, Slides, and Forms (Google Workspace Business Standard)

## Category
Files

## Status
Active

## Purpose
The default store for files and client-facing documents that live outside this repository.

## Coordination Guidance
- Store files in Google Drive: one shared drive or folder per client, never shared across clients.
- Repository records link to a Drive file and never copy its content into the repository. One exception: a client's signed order form PDF is stored as signed in `clients/<slug>/order-forms/`; the client's own Drive folder may keep the same file under `Order Forms/`.
- Client folder layout: each client's own folder holds `Reports/YYYY-MM/` and `Presentations/YYYY-MM/`, one subfolder per month named `YYYY-MM`, `Order Forms/`, and `Personal Data/`. A client deliverable is exported there as a PDF and sent from a Gmail draft by a person. The folder never holds another client's file.
- Personal data: `Personal Data/` is the one place for personal data about anyone other than the client's primary contact in `client.md`, such as the client's own customers, leads, or event attendees. The repository links to a file there and never copies it; that data never enters a commit, a GitHub issue, or Slack, and a working copy in `tmp/` is deleted when the run ends.
- Order forms: `setup-order-form` is the standard route. It exports each confirmed form, unsigned, to the client's own folder as `Order Forms/<YYYY-MM-DD>-<name>.pdf` (`formats/external/order-form.md`); the unsigned PDF lives only in Drive, never in the repository.
- Refused upload: when an upload is refused because the file was given as a file reference (the app running the session refuses it before it reaches Drive), retry once with the file inline if it is at most 20 MB. When that retry is refused, the file is larger, or the agent cannot write to the folder at all, do not retry by another route (no copy, no access request) and do not stop silently: tell the user the file not uploaded, its local path, and the exact client folder and file name to save it under, then carry on; a skill that drafts an email still saves the draft under the `gmail` record's Attached wording and Refused attachment rules. A skill that uploads or attaches a file follows this record and the `gmail` record rather than carrying its own fallback.
- Client-facing documents, models, and decks are Google Docs, Sheets, and Slides. Where a `formats/external/` contract governs a document, follow that contract.
- Intake and questionnaires sent to clients or staff use Google Forms.
- `setup-client` never searches Drive to fill a gap in a client record.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
- MCP server: Google_Drive; tools: search_files, list_recent_files, get_file_metadata, get_file_permissions, list_file_revisions, list_shared_drives, get_shared_drive_metadata, read_file_content, download_file_content, create_file, copy_file, update_file
- MCP server: Google_Docs; tools: read_doc, update_doc

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Confirm access to each assigned client's folder or shared drive. | All | Each assigned client's folder opens. | — |

## Owner
None

# google-docs-esignature
## Display Name
Google Docs eSignature (Google Workspace Business Standard)

## Category
Signatures

## Status
Active

## Purpose
The default system for getting signatures.

## Coordination Guidance
- Get a signature: Google Docs eSignature is the one default, for agreements, statements of work, and approvals prepared as Google Docs or PDFs.
- Send a signature request only after a person approves the document and the signers.
- Track the request to completion, then link the signed copy from the repository record it belongs to.
- Order forms: `setup-order-form` is the standard route. It walks the user through requesting eSignature on the exported PDF in Google Docs and placing each signatory's fields; the user sends the request. The signature is tracked as a `Client Ask`, and `update-contracted-products` stores the signed PDF and closes the ask.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Confirm eSignature requests can be sent from the user's account. | sales, customer-success-manager, onboarding | The eSignature option appears on a test Doc. | — |

## Owner
None

# slack
## Display Name
Slack Pro

## Category
Messaging

## Status
Active

## Purpose
The default system for internal coordination and notifications, and for shared channels with clients.

## Coordination Guidance
- Internal coordination happens in Slack channels and threads, with one internal channel per client. Never discuss two clients in one channel.
- Shared channels with client contacts use Slack Connect, one per client.
- Application notifications go to the owning role's channel or user group.
- Use huddles for quick internal calls, and Workflow Builder, scheduled messages, and reminders for routine nudges and requests.
- Canvases and lists may show repository data, but they are copies, never the source of truth.
- The GitHub and Google apps for Slack bring activity from those systems into Slack.
- A decision that exists only in Slack does not exist until it is recorded in the repository. `setup-client` never searches Slack to fill a gap in a client record.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
- MCP server: Slack; tools: slack_search_channels, slack_search_users, slack_search_public, slack_search_public_and_private, slack_list_user_channels, slack_list_channel_members, slack_read_channel, slack_read_thread, slack_read_canvas, slack_read_list, slack_read_file, slack_read_user_profile, slack_send_message_draft

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Join each assigned client's internal channel and Slack Connect channel and the owning role's channel, and set the time zone. | All | Each channel shows as joined and the profile shows the time zone. | — |

## Owner
None

# github
## Display Name
GitHub Team

## Category
Work Management

## Status
Active

## Purpose
The system of record for this repository and the work layer for tracking work.

## Coordination Guidance
- This repository on GitHub is the system of record for every governed document.
- Changes reach the main branch by pull request, reviewed under branch protection with required reviewers and CODEOWNERS.
- Track work in GitHub Issues and GitHub Projects as `system/work-layer.md` defines: issue types, sub-issues, labels, assignment, and what an issue may hold. That record governs; this one does not repeat it.
- GitHub Projects show the work with custom fields, iterations, and built-in automations.
- GitHub Actions run scheduled and on-push automation, such as the `sync-github` workflow.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
- Command: `python3 scripts/client-issues.py`
- Command: `gh issue view`
- Command: `gh issue list`

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Accept the organization invitation, confirm access to this repository and the Client Issues project, and watch issues labelled with the user's role. | All | The repository and project open, and notifications are on. | — |

## Owner
None

# password-manager
## Display Name
Password manager (vendor chosen in setup-application)

## Category
Identity

## Status
Planned

## Purpose
The one place shared and client logins live, so a login is never kept or sent anywhere else.

## Coordination Guidance
- Shared and client logins live only in the organization's password manager, kept per client and never shared across clients.
- A login is never sent by email, Slack, or chat, and is never written into this repository, a commit, a GitHub issue, a skill, a scheduled task, or `tmp/`. Share a login only through the password manager's own sharing.
- The agent never reads, copies, or handles a login and has no connector or command-line access to the password manager. When work needs a login, a person signs in.
- Records name the setup step, never a login, a vault item, or its value.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Keep every login used for the work in a password manager, with two-step login turned on. | All | The user confirms it. | — |

## Owner
None

# wordpress
## Display Name
WordPress

## Category
Other

## Status
Planned

## Purpose
The organization's public website and the home of its Trust Center at `https://<Public Domain>/trust/`. `update-legal-documents` publishes the standard legal documents there as numbered releases, and every catalog product's terms as an unversioned page, so order forms can cite them by a simple URL.

## Coordination Guidance
- Publish legal documents: only `update-legal-documents` in `publish` mode, through `scripts/publish-trust-center.py`, after the operator's explicit yes for that run. Never edit a Trust Center page by hand or through any other tool.
- The repository is the source of truth: the text lives in `system/legal/`, and the site shows a published copy. A change starts in the repository and reaches the site only as a new release.
- A release page (`/trust/vN/` and the pages under it) is created once and never changed. The current pages (`/trust/`, `/trust/<slug>/`, and `/trust/releases/`) are updated on each release.
- Product terms pages (`/trust/products/` and `/trust/products/<slug>/`) are not versioned and belong to no release: they are updated on every publish run, a run that changes only products makes no release, and a retired product's page stays up, marked as no longer sold. Only the product's Name, Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions are published.
- The rest of the website is out of scope for agents.

## Data Mapping
### Repository to WordPress
| Repository source | WordPress page | Translation |
| --- | --- | --- |
| `system/legal-document` document with registry Publish `yes`, in release N | Page with slug `<slug>` under the page `vN`, which sits under the top-level page `trust` | Title: the document's first heading with placeholders filled. Content: the Trust Center menu, then the body converted from Markdown to HTML with placeholders filled from `system/organization` and links pointed at the current addresses, then a "Release N. Effective <date>." line. |
| The same document, current release | Page with slug `<slug>` under `trust` | The same content; updated on each release. |
| Release N (a `system/legal-publications` `# Releases` row) | Page with slug `vN` under `trust` | An index of the release's documents with the release number and effective date. |
| All `# Releases` rows | Page with slug `releases` under `trust` | A list of every release, newest first, each linking its index. |
| The current release | The top-level page `trust` | An index of the current version of every published document, the current products under "Product Terms", the retired ones under "Retired Products", and a link to the releases page. |
| A `system/product` file in `system/products/` or `archive/products/` | Page with slug `<slug>` under the page `products`, which sits under `trust` | Title: the product Name. Content: the Trust Center menu, then the Description, Deliverables, Client Responsibilities, Service Limits, and Exclusions converted to HTML, preceded for a retired product by "No longer sold; governs existing orders.", then the date it was last updated. Updated on every publish run. |
| The whole catalog | Page with slug `products` under `trust` | An index of current and retired products. A release page's menu links this index instead of listing products. |
| `system/organization` field values | Text inside every page | Each bracketed placeholder is replaced by its value. |

### WordPress to repository
| WordPress concept | Repository destination | Translation |
| --- | --- | --- |
| A successful live publish of release N | A new `# Releases` row in `system/legal/publications.md` | Release N, the publish date, `https://<Public Domain>/trust/vN/`, and the repository commit it was built from. |
| A product page published for the first time, or republished after its published content changed | Its `# Product Pages` row in `system/legal/publications.md`, added or refreshed | The product Name, `https://<Public Domain>/trust/products/<slug>/`, the publish date, and the repository commit. |

### Identity and links
A page is identified by its slug and its parent page. The release number in `system/legal/publications.md` ties a release to its `vN` page; the document slug ties a registry row to its pages.

### Authority and timing
The repository wins for every mapped concept. The mapping is applied only when `update-legal-documents` runs `publish` and the operator says yes.

### Unmapped concepts
The Guide (registry Publish `no`), registry statuses, a product's Specification, Pricing Model, Pricing Unit, Standard Price, Price Options, Price Floor, Floor Approver, Default Discounts, Convenience Exit Flexibility, Onboarding, and Internal Notes, and every other page, post, comment, menu, and theme setting on the site.

## System Administration
- Choose the WordPress site that serves the organization's Public Domain (`system/organization.md`); the Trust Center lives at its `/trust/` path.
- Create a top-level page with the slug `trust`. The publish script updates its content and creates every Trust Center page beneath it.
- Create a WordPress user for publishing with a role that can create and edit pages, and create an Application Password for it in that user's profile.
- The System Administrator who publishes keeps the site address, that user name, and the Application Password in their own environment as `WORDPRESS_SITE`, `WORDPRESS_USER`, and `WORDPRESS_APP_PASSWORD`, for example in their shell profile or keychain. They are never written into this repository, a skill, a chat, or a log.

## User Connection
None

## Agent Permissions
- Command: `python3 scripts/publish-trust-center.py --dry-run`

## User Setup
None

## Owner
None

# claude
## Display Name
Claude (Anthropic)

## Category
AI

## Status
Planned

## Purpose
The model provider the agents in this application run on. It receives the client material an agent reads or writes while it works.

## Coordination Guidance
- Agents send client material only to an AI service that is an `Active` `AI` record in this file. This record, or the record of the provider of the vendor named in `AGENTS.md` -> `## Vendor`, is set `Active` only when the operator confirms the vendor and model provider review in `system/legal/ai-usage-policy.md` Section 10 is done.
- The provider must not use Customer Data to train models made available to other customers or to the public (Section 8.1 of that policy).
- No other AI service, such as a chat assistant, transcription, or writing tool, receives client material until it is recorded here as an `Active` `AI` record.

## Data Mapping
None

## System Administration
None

## User Connection
None

## Agent Permissions
None

## User Setup
None

## Owner
None
