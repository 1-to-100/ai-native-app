---
name: list-my-skills
description: Show a user the skills their roles can use, primary role first, by stage group, then role group, then shared, and by process within each, with each process's Process Skill marked as the place to start. Read-only.
roles: system-administrator, sales, customer-success-manager, onboarding
summary: Show the skills your roles can use, primary role first, by stage group, role group, then shared, marking each Process Skill as the start.
---

# list-my-skills

## When to use

Use this skill when a user wants to know which skills their roles can use, most of all right after being assigned a role. Use `train-me` for the full interactive curriculum.

## Boundaries

- **Entry.** The operator or user invokes it with no argument, a role slug, or `all`.
- **Graduation.** The list is presented and the working tree is unchanged.
- **Unknown user.** No record in `system/users.md` has the invoker's email. Ask for a role slug instead.
- **Unknown role.** The slug is not an `Active` role in `system/user-roles.md`. List the Active roles and stop.
- This skill is read-only. It writes no governed file and creates no file.

## Inputs

- Optional argument: nothing (every role the invoker holds, primary role first), a role slug, or `all` (every `Active` role).
- The invoker's email address, asked once if it is not known and no argument is given.

## Reads

- `system/users.md` (the invoker's record only) and `system/user-roles.md`.
- The front matter (`roles`, `group`, `summary`) of every `.agents/skills/*/SKILL.md`, and the Skill groups rule in `.agents/skills/AGENTS.md`.
- The lifecycle stage files in `process/`, for each stage's `#### Stage Skill` and each process's `## Process Skill`.

## Procedure

1. **Resolve the roles.** With no argument, find the invoker's record in `system/users.md` by email and take every role in its `## Roles`, in their order: the first is the primary role. With a slug, use that role. With `all`, use every `Active` role. Name the roles shown at the top, the primary role first and marked `primary`.
2. **Collect the skills.** For each role, take every skill whose `roles` includes it. List a skill once even when several of the roles can use it.
3. **Group them.** Put each skill under its `group`: the stage groups first (one per lifecycle stage file, in file-name order), then the role groups (one per role shown that has a group, the user's primary role first and then the user's other roles in their order; for a slug or `all`, in `system/user-roles.md` order), then `Shared` for a skill with no `group`. Leave out a group with no skill to show. Within each group, put each skill under the process whose stages name it, or `General` when no stage names it, and mark a process's `## Process Skill` as `start here`.
4. **Present.** For each skill give its name and its `summary`. Say how to invoke it in the target environment from `AGENTS.md`.

## Writes

None. The working tree is unchanged.

## Stops when

The skills are presented, or the role or user cannot be resolved and the invoker was told why.

## Never

- Never write, create, or edit any file.
- Never read another user's record or any client folder.
- Never list a skill whose `roles` includes none of the roles shown.
