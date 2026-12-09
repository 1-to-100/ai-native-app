---
title: External Systems
format: system/external-systems
format_version: 5
created: 2026-10-22
created_by: springer@1to100.com
updated: 2026-12-09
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

## Data Mapping
None

## System Administration
None

## User Connection
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Create a Gmail label for each assigned client and file that client's existing threads under it. | All | Each assigned client has its own label. | — |

## Owner
None

# google-calendar
## Display Name
Google Calendar (Google Workspace Business Standard)

## Category
Calendar

## Status
Planned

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

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Set working hours and the time zone in Calendar settings. | All | Calendar settings show working hours in the user's time zone. | — |
| Create three appointment booking pages of 15, 30, and 60 minutes, each adding a Google Meet link. | sales, customer-success-manager | Each page opens and offers slots. | Booking Links |

## Owner
None

# google-meet
## Display Name
Google Meet (Google Workspace Business Standard)

## Category
Meetings

## Status
Planned

## Purpose
The default system for video meetings and meeting notes.

## Coordination Guidance
- Video meetings: Google Meet is the one default.
- Notetaking: Google Meet is the one default. Use Gemini "Take notes for me", with the meeting's recording and transcript.
- Summaries, decisions, and action items from the meeting notes are recorded back in the repository record they belong to. A decision that exists only in a transcript does not exist.
- Notes, recordings, and transcripts are linked, not copied, from the repository.

## Data Mapping
None

## System Administration
None

## User Connection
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
Planned

## Purpose
The default store for files and client-facing documents that live outside this repository.

## Coordination Guidance
- Store files in Google Drive: one shared drive or folder per client, never shared across clients.
- Repository records link to a Drive file and never copy its content into the repository. One exception: a client's signed order form PDF is stored as signed in `clients/<slug>/order-forms/`; the client's own Drive folder may keep the same file under `Order Forms/`.
- Client-facing documents, models, and decks are Google Docs, Sheets, and Slides. Where a `formats/external/` contract governs a document, follow that contract.
- Intake and questionnaires sent to clients or staff use Google Forms.
- `setup-client` never searches Drive to fill a gap in a client record.

## Data Mapping
None

## System Administration
None

## User Connection
None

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
Planned

## Purpose
The default system for getting signatures.

## Coordination Guidance
- Get a signature: Google Docs eSignature is the one default, for agreements, statements of work, and approvals prepared as Google Docs or PDFs.
- Send a signature request only after a person approves the document and the signers.
- Track the request to completion, then link the signed copy from the repository record it belongs to.

## Data Mapping
None

## System Administration
None

## User Connection
None

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Confirm eSignature requests can be sent from the user's account. | sales, customer-success-manager | The eSignature option appears on a test Doc. | — |

## Owner
None

# slack
## Display Name
Slack Pro

## Category
Messaging

## Status
Planned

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
Planned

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

## User Setup
| Step | Roles | Check | Fills |
| --- | --- | --- | --- |
| Accept the organization invitation, confirm access to this repository and the Client Issues project, and watch issues labelled with the user's role. | All | The repository and project open, and notifications are on. | — |

## Owner
None
