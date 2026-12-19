---
name: setup-client
description: Build a complete client folder under clients/ from whatever information the operator provides, then interview the operator to fill every blank required field and validate with check.py.
roles: sales, customer-success-manager, onboarding
summary: Build a complete client folder from whatever the operator provides, then interview to fill every blank required field.
---

# setup-client

## When to use

A client or primary business entity is ready to be onboarded. The operator may provide pasted text, notes, files, a folder, or nothing at all. This skill builds the folder from what it is given and asks for the rest. Run it once per client.

## Boundaries

This skill creates `clients/<slug>/` and interviews the operator until every required field is answered or tracked. It does not discover prospects, negotiate commercial terms, or change application mechanisms. Mechanism changes go to `improve-process`. Later review of open issues is `review-open-issues`.

- **Entry.** The operator names a client to onboard. The slug does not yet exist in `clients/` or `archive/`.
- **Graduation.** Every required field is written into its target document or tracked as an open `Gap` client issue in GitHub. Every issue closed during the interview has its Resolution comment and, when significant, a matching decision-log row. `clients/README.md` includes the client. `python3 scripts/check.py <slug>` passes with zero errors, and `tmp/setup-report-<slug>.md` is written.
- **Onboarded.** The client folder is lint-clean and can enter the application's operational work.
- **Work layer disabled.** `system/work-layer.md` is `Disabled`. Stop before creating anything and point the operator to `setup-application`: a client's gaps are tracked as GitHub client issues, which need the work layer `Enabled`.
- **Slug taken.** `clients/<slug>/` or `archive/<slug>/` exists. Stop and ask for a different slug or hand off to `review-open-issues`.
- **Retired later.** When an active client leaves, run `update-client-engagement` `exit`, which archives the folder and ends every user's access to it.
- Never create a client folder outside this skill.
- Client work reads only this client's slug in the users' `## Assigned Clients` in `system/users.md`.

## Inputs

- Whatever the operator supplies: pasted text, notes, file paths, or a folder. It may be nothing.
- The client slug (lowercase kebab-case). Propose one from the client's name and confirm it.
- Operator email address, asked once if it is not known.
- The operator's answers during the interview.

## Reads

- Only the files the operator names. Never search Slack, email, or Drive to fill a gap.
- `formats/README.md`, `formats/clients/client.md`, `formats/clients/process-runs.md`, and `formats/clients/decision-log.md`.
- `system/work-layer.md` and `formats/system/work-layer.md` (the Client Issue Shape).
- `system/users.md`.
- `clients/README.md` and `clients/AGENTS.md`.

## Setup ledger

The Setup Ledger lists everything that stands between what the operator provided and a settled client folder. Open it at the start, add to it as soon as an item appears, and walk it with the operator. Add an entry for each of these:

- A required field the operator's information does not answer.
- A value that conflicts between two things the operator provided.
- A `scripts/check.py` warning, or an error that cannot be resolved from what was provided.

Each entry holds: `#`, `Step`, `Area`, `Item`, `Evidence`, `Recommended Approach`, and `Issue` (the GitHub client issue number, `issue #<n>`, once opened). The recommended approach never invents a fact.

## Procedure

1. **Gather what exists.** Ask the operator for anything they have on the client and read the files they name. Propose a slug and confirm it. Stop if `clients/<slug>/` or `archive/<slug>/` exists, or if `system/work-layer.md` is `Disabled`. Ask whether the folder is for a client the organization bills (`Client`, the default) or for the organization's own internal work (`Internal`). For a `Client`, ask whether the client has signed an order form, and for the signed PDF of each one in force; an `Internal` folder has none.
2. **Draft from the information.** Extract only facts the operator's information states. Map them to the fields of `client.md`. For `## Owner Role`, propose `customer-success-manager` when that role is `Active` in `system/user-roles.md` and allowed as an Owner Role, and accept only another role that rule allows: an `Active` role named in the `roles` front matter of both `update-client-owner` and `update-client-engagement` (`formats/clients/client.md`); when `customer-success-manager` is not allowed, ask for the owning role from the allowed roles with no default. Never write a person's name or email there. Ask who serves the client in each role, for `## Team` (optional; none is allowed, and `None` is not a gap and opens no issue): each row `| <role-slug> | <user email> |` names an `Active` user in `system/users.md` who holds that role and whose `## Assigned Clients` already names the slug, at most one row per role; a user not yet assigned is added through `setup-user` after the folder exists, which offers the row then. A practice client's Team is always `None`. Write `## Engagement Status` as `Active`, `## Account Type` as the operator's answer (`Client` unless they said `Internal`), and `# Pause`, `# Exit`, and `# Client Handling Notes` as `None`; they are not gaps and open no issue. Add a handling note only when the operator supplies one, as `- <the operator's role Display Name>, <today>: <note>` with its source when known, and never a person's name, a contact detail, an amount, or a fact that belongs in another section. What the client contracted is taken only from signed order form PDFs, in step 4. Do not infer or fill a field from anything else. Open the Setup Ledger with an entry for every required field still unknown.
3. **Create the client directory.** Create `clients/<slug>/` and write `client.md`, `process-runs.md` (with `# In Flight` and `# Completed` as `None`; this step opens no run itself, and the onboarding runs a signed order form's products name are opened in step 4 by `update-contracted-products`), and `decision-log.md`, each with the client YAML header. Set `format` to the governing identifier, `format_version` to that contract's current version, `client` to the slug, `created` and `updated` to today, and both actor fields to the operator email. Write `None` in every unknown field.
4. **Record signed order forms.** Add the client to `clients/README.md`. Tell the operator who the account owner is: the user in the `## Team` row for the Owner Role, or, with no such row, the one `Active` user whose `## Assigned Clients` names the slug and who holds the Owner Role in any position of their `## Roles`. When two such users hold it and the Team names neither, ask which one owns the account and write that Team row. When there is none yet, say so and point to `setup-user` to assign one; `check.py` warns until then. Hand each signed order form PDF the operator supplied to `update-contracted-products`, oldest first, which stores it as signed and writes `contracted-products.md`. When the client has signed none, write no `contracted-products.md`. For an `Internal` folder, hand the lines the operator states to `update-contracted-products` instead, which records them at `0.00` with Source `Internal`; with none, write no `contracted-products.md`.
5. **Lint.** Run `python3 scripts/check.py <slug>`. Fix mechanical formatting and add anything unresolved to the Setup Ledger.
6. **Interview for the blanks.** Walk the Setup Ledger one entry at a time, asking the operator for the missing value with the evidence and a recommended approach. The operator answers, accepts the recommendation, or defers.
   - **On answer:** Write it into the document named by `Area`. If the entry has a client issue, apply the significance test in `formats/clients/decision-log.md`: when significant, append one row to `decision-log.md` whose `Source` is `issue #<n>` and whose `Area` matches the issue, and close it with `python3 scripts/client-issues.py close --client <slug> --number <n> --resolution "<what was decided and the row>"`; otherwise close it with `--no-decision` and a short reason. Update `updated` and `updated_by` on each file written.
   - **On defer:** Open a `Gap` client issue with `python3 scripts/client-issues.py open --client <slug> --kind Gap --area "<Area>" --summary "<field>" --issue "<what is missing and why it matters>" --next-step "<who does what>"`, or keep the existing one, and record its number in the ledger. The issue's role defaults to the client's Owner Role; pass `--role <slug>` only when another role owns it.
   - Run `python3 scripts/check.py <slug>` after every write.
7. **Write the setup report.** Write `tmp/setup-report-<slug>.md` listing every file written and the final outcome of each ledger entry. Run `python3 scripts/check.py`.

## Writes

- `clients/<slug>/client.md`, `clients/<slug>/process-runs.md`, and `clients/<slug>/decision-log.md`.
- `Gap` client issues in GitHub, only through `scripts/client-issues.py`.
- `clients/<slug>/contracted-products.md` and `clients/<slug>/order-forms/`, only through `update-contracted-products`.
- `clients/README.md`.
- `tmp/setup-report-<slug>.md`.

## Stops when

The interview has covered every ledger entry, every entry is either written into its target document or tracked as an open `Gap` client issue, every issue closed during the interview has its Resolution comment and, when significant, a matching decision-log row, both `python3 scripts/check.py <slug>` and `python3 scripts/check.py` pass with zero errors, and the setup report is written. The operator commits.

## Never

- Never overwrite an existing `clients/<slug>/` or `archive/<slug>/` folder.
- Never invent a value for an unanswered field. Write `None` and open a `Gap` client issue.
- Never write a recommended approach into a document unless the operator accepts it.
- Never close an issue without the target write, and the decision-log row when it is significant, in the same change.
- Never read Slack, email, or Drive outside the files the operator names to fill a gap.
- Never store a payment card or bank number.
- Never commit the setup report.
