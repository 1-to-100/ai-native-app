---
name: train-me
description: Teach one recorded user the application scope, their roles (primary first), and the actions and decisions that are theirs (format concepts and verification only for the System Administrator), and let them practise their role's skills on fictional practice clients with the agent playing the client.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Learn what your roles do in this application, primary first, then practise each role's skills on fictional practice clients.
---

# train-me

## When to use

Use this skill when a person wants to learn how this application works, or when an operator asks to train a named user. It has three modes:
- `teach` (the default) walks the topics below, specific to the learner's roles and assigned clients.
- `practice [role]` lets the learner run their role's skills on the fictional practice clients in `clients/practice-*/`, with the agent playing the client.
- `practice reset` restores the practice clients to their committed state.

## Boundaries

- **Entry.** The user exists in `system/users.md`, and the operator invokes this skill for that user's email. `setup-user` has recorded the user's roles (the first is the primary role). Assigned clients may be `None`.
- **Graduation.** For `teach`: the user has acknowledged every required topic or has stopped at a named topic. For `practice`: the learner finished or stopped the sequence, with progress kept. Either way, `tmp/train-me-<email-slug>.md` records it. No governed file outside `clients/practice-*/` is changed, unless the user discovered a defect, which is handed to `review-question-journal` or `add-to-backlog`.
- **Completed.** Every required topic was acknowledged, or every practice step was done or skipped.
- **Stopped.** The user stops early. The report names the last completed topic or practice step.
- **Unknown user.** The email is not in `system/users.md`. Stop and point the operator to `setup-user`.
- **No practice clients.** `clients/` holds no `practice-*` folder. Say so and stop; an application adds practice clients through `setup-application` or `improve-process`.
- **Teach only what the learner does.** Teach each learner only the actions they take and the decisions they make. Checks, scripts, syncs, and unattended agent runs are mentioned only by what they put in front of the learner (a warning to fix, a result to check, a reminder, a failure to handle, a report). Never present a `Manual` task as automated, or an agent task as hand work. Format concepts, scripts, and verification are taught only when the learner holds the `system-administrator` role (in any position of their `## Roles`).

## Inputs

- The learner's email address. If it is omitted, list the `Active` emails in `system/users.md` and ask the operator to pick one.
- The mode, and for `practice` an optional role (default: the learner's primary role, then each other role they hold on request; any `Active` role in `system/user-roles.md` may be chosen).
- Acknowledgement of each topic, the learner's moves in practice, or an explicit request to stop.

## Reads

- Root `AGENTS.md` and `docs/build-any-ai-application.md`.
- `system/users.md` (the learner's record), `system/user-roles.md`, and the learner's assigned clients.
- `process/README.md` and the lifecycle stage files holding the processes named by the learner's roles, or whose tasks a role the learner holds owns, backs up, or supervises.
- `.agents/skills/README.md` and the skills whose `roles` include a role the learner holds (or the practice role).
- `formats/README.md` and the format contracts, only for a System Administrator.
- For `practice`: every file in `clients/practice-*/`, and each practice client's issues through `python3 scripts/client-issues.py list --client <practice-slug> --state all`.
- `tmp/train-me-<email-slug>.md` when it exists, to resume.

## Procedure

### teach

Teach the topics below in order, skipping every topic marked *System Administrator only* unless the learner holds the `system-administrator` role. For each topic, explain it from the files you read in terms of what the learner does and decides, tie it to the learner's roles (the primary role first) and assigned clients, then ask the learner to acknowledge it or ask a question. Answer a question from the repository. If the repository cannot answer it, and the question was not one this skill requires, append it to `system/question-journal.md` as an `# Open` row and continue. Do not turn the training session into a mechanism change.

1. **Scope.** What this application is for, and what is out of scope, from root `AGENTS.md`.
2. **The learner's roles.** Their primary role's purpose, core tasks, and processes, and the skills whose `roles` include it; then the same for each other role they hold, in their order, naming only the skills not already covered. The order of their roles sets what they see first, never who owns a task. Then each assigned client slug, and any client whose `## Team` names them in a role. Do not describe assigned clients for anyone else.
3. **Format concepts.** *System Administrator only.* Namespaced format identifiers, the system header versus the client header, `None`, exact vocabulary display names, and record headings as references.
4. **The learner's steps.** The processes the learner's roles take part in, the tasks a role they hold owns or backs up, each task's Type (what the learner does on a `Manual` task, decides on an `Agent Interactive` task, only triggers on an `Agent On Demand` or `Code` task, and never touches on an `Agent Scheduled`, `Agent Triggered`, or `Agent Review` task except to handle its failure), and the skills they run for them. What they decide at each task, and where a task stops for them. `find-next-steps` puts the steps that match their roles in front of them, the primary role's first, and `report-client-status` shows them one client's picture. An unattended task is named only by what it hands the learner, such as a result to check or a failure to handle. For a System Administrator also: the lifecycle stage files in `process/`; every task has a Type and an Owner Role (users who hold the first Owner Role are the default assignees, later roles back up), including an agent or code task, whose owner triggers it and receives its failures; every process names a supervisor role; a task starts when the one before it graduates, a Description's "Runs only when" condition, its graduation criteria, and its branching paths tell an agent where to stop; schedules and triggers live in skill front matter; and shipped skills carry those rules themselves.
5. **Approval gates.** A material change waits for the learner's or another person's explicit approval. Silence is not approval. For a System Administrator also: an agent is never an actor in a document header.
6. **Source of truth.** *System Administrator only.* When files disagree, authority runs from root `AGENTS.md` to the process, then the format, then subtree rules, then the skill, then `scripts/check.py`, then the data files. The format wins on document structure.
7. **Client isolation.** Work on one client never refers to, copies from, or compares with another client. For a System Administrator also: `system/` may name a client slug only in a user's assigned clients and never holds that client's business facts.
8. **Issues, asks, and decisions.** What the learner records and decides: a missing fact is a `Gap`, a material issue the client raised is a `Client Issue`, and something we need from the client is a `Client Ask` with a due date, a default, and one reminder; their skills open and close these for them in GitHub. A significant answer becomes a decision. A later change to the application goes to the backlog with `add-to-backlog`. A question a skill did not require goes to the question journal. For a System Administrator also: each client's `process-runs.md` holds its runs in flight (process, task, responsible party, `Agent` on a task no person works on); skills reach client issues only through `scripts/client-issues.py`, and work on one client lists only that client's `client:<slug>` issues though the `Client Issues` project shows every client; a decided answer goes to `decision-log.md` with `Source` `issue #<n>`; and a journal question closes only when a change makes it unnecessary.
9. **Their own account.** The learner's own connections, setup steps, booking links, and scheduled duties are `setup-my-account`, which they can re-run any time. Credentials never go in the repository or in chat. For a System Administrator also: shared system setup is `setup-application`.
10. **Verification.** *System Administrator only.* A governed edit is not finished until `python3 scripts/check.py` passes; the other scripts in `scripts/README.md` and what each puts in front of people.
11. **How the application changes.** `add-to-backlog` holds a change for later, and `improve-process` refines, plans, implements, and independently reviews a mechanism change. For a System Administrator also: reviewing and approving those changes, and `upgrade-app`, which brings the repository up to the current template paradigm.

After the last acknowledgement, or when the learner stops, write `tmp/train-me-<email-slug>.md` with the email, the date, the topics acknowledged, and the topic where they stopped, if any. When every topic was acknowledged and practice clients exist, offer `practice`.

### practice

1. **Pick the role and resume.** Use the role the learner named, or their primary role; when they hold other roles, offer those after the primary role's sequence. Refuse a role that is not `Active` in `system/user-roles.md` and list the Active roles. Read `tmp/train-me-<email-slug>.md` for earlier practice progress, and resume after the last step recorded as done for this role unless the learner asks to repeat one.
2. **Work out the sequence now.** From the skills whose `roles` include the role, in the order their processes use them, and from each practice client's current state (its blank fields, open issues, contracted products, and runs), list the practice steps that make sense right now: for example, filling the new client's gaps with `review-open-issues`, or reporting on the established client with `report-client-status`. Every `Active` role gets a sequence this way; for `onboarding`, for example, walking through building the new client with `setup-client`, then filling its gaps with `review-open-issues`, and reading the established client's contracted lines and runs with `report-client-status`. Nothing is stored as a lesson script; the sequence is derived again on every run. A skill or mode that writes outside `clients/practice-*/` and the local practice issue store is walked through in chat only, with no file written: `setup-user`, `remove-user`, `setup-client`, `update-product`, `setup-my-account`, `update-client-owner` (it edits `system/users.md`), and `update-client-engagement` in `exit` mode (it moves the folder to `archive/` and edits `clients/README.md` and `system/users.md`). Reset restores only `clients/practice-*/`, so nothing a practice step writes may land anywhere else.
3. **Run each step on a practice client.** The learner runs the real skill, naming the practice slug explicitly. Where the skill needs the client, play the client in chat, answering only from that practice client's records and saying "I don't know" for anything they do not hold; begin every such reply with `(simulated client)`. Practice client issues go to the local practice store through `scripts/client-issues.py`, never to GitHub. A Gmail draft made in practice, by this skill or any skill it drives (such as `review-open-issues` or `update-client-engagement`), has its subject start with `[PRACTICE]`, is addressed only to the practice client's `example.com` contact, is never sent, and is deleted at the end of the step.
4. **Keep progress.** After each step, append it to `tmp/train-me-<email-slug>.md` with the role, the practice slug, the skill, and done or skipped.
5. **Close.** Remind the learner that practice changes are not committed and can be cleared with `train-me practice reset`.

### practice reset

Run `python3 scripts/reset-practice-clients.py` and report what it restored. It touches only `clients/practice-*/` and the local practice issue store.

## Writes

- `tmp/train-me-<email-slug>.md`.
- In `practice`: files in `clients/practice-*/` and the local practice issue store `tmp/practice-issues/`, only through the skills the learner runs. Never committed from this skill.
- An `# Open` row in `system/question-journal.md` only when the learner asks a question this skill did not require and the repository cannot answer it.

## Stops when

The learner has acknowledged every topic, or finished or stopped the practice sequence, and the training report is written. If the email is not in `system/users.md`, the skill stops before teaching and points the operator to `setup-user`.

## Never

- Never invent a role task, client fact, or metric to make the lesson feel complete.
- Never teach another person's assigned clients.
- Never teach format concepts, scripts, or verification to a learner who does not hold the `system-administrator` role.
- Never use a real client in practice, assign a practice client to a user, or copy real client data into a practice client.
- Never answer as the simulated client from anything but the practice client's records, and never without the `(simulated client)` label.
- Never send anything in practice; a Gmail draft stays a draft and is deleted.
- Never commit practice changes; `setup-application` and `improve-process` own the committed practice clients.
- Never change a process, format, or skill during the lesson. Capture a real defect as a journal row or tell the operator to run `add-to-backlog`.
- Never store a secret in the training report.
