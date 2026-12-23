---
name: upgrade-app
description: Plan and apply an upgrade from the current template application, then independently review the result.
roles: system-administrator
group: system-administrator
summary: Plan and apply an upgrade to the current template application, then review the result independently.
---

# upgrade-app

## When to use

Use this skill when the operator wants this repository brought up to the current template application paradigm at `https://github.com/1-to-100/ai-native-app`. The template's `docs/build-any-ai-application.md` is the process to follow.

## Boundaries

- **Entry.** The operator invokes this skill, the worktree has no unrelated uncommitted changes, and `https://github.com/1-to-100/ai-native-app` is reachable.
- **Overlap and conformance review.** Before creating a new skill or changing what an existing skill does (a new or changed mode, task, branch, schedule or trigger entry, record it writes, or stop), give a fresh-context subagent the skill's purpose and name (and, for a change, the change), the inventory in `.agents/skills/README.md`, and every lifecycle stage file in `process/`. It names every skill, or mode of a skill, that already covers the work; says whether the name follows the convention in `.agents/skills/AGENTS.md`; says which group the skill takes under the Skill groups rule there (the stage group when only one lifecycle stage file's processes name it as a Task Skill or Process Skill, otherwise the role group when its `roles` hold exactly one role, otherwise shared) and whether a new skill's name starts with that group's prefix; and names the process task the skill carries out, the task whose work calls for it, or that it is a shipped procedure carrying its own task rules, with a verdict of `Conforms` (it contradicts no task's Type, Owner Role, graduation criteria, branches, records, or the process's rules) or `Conflicts` naming the process and task. Create a new skill only when the operator confirms none fits; otherwise add a mode to the existing skill. A new skill also declares `roles`, and `group` when it takes one, in its front matter.
- **Process first.** A template skill, or a change to one, that the review finds in `Conflicts` with a process this repository defines is not applied. The upgrade plan names the skill, the process, and the task, leaves that skill as it is, and the final report tells the operator the process must change first through `improve-process`.
- **Graduation.** The upgrade plan is in `docs/upgrades/`, the review subagent reports no remaining gaps, and `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py` exit with zero errors.
- **Upgraded.** Tell the operator the upgrade is complete. The operator reviews the diff before commit.
- **Blocked.** Unrelated uncommitted work or an unreachable template URL stops the skill before any upgrade edit.
- **Review failed.** The final review subagent could not make the repository match the upgrade plan. Stop with the findings still open.

## Inputs

- Operator confirmation to start the upgrade.
- A worktree with no unrelated uncommitted changes.
- Network access to the template repository.

## Reads

- The local `docs/build-any-ai-application.md`, so the comparison has a starting point.
- After the clone: the template's `docs/build-any-ai-application.md` and the template files that document names, including root `AGENTS.md`, `process/`, `formats/`, `system/`, `.agents/skills/`, and `scripts/`.
- This repository's lifecycle stage files in `process/`, for the overlap and conformance review of each skill the plan adds or changes.

## Procedure

1. **Preflight.** Run `git status --short`. If it shows uncommitted changes, stop and tell the operator to commit or stash them first. Do not discard local work. Confirm the template URL `https://github.com/1-to-100/ai-native-app`.
2. **Clone the template.** Clone that URL into a temporary directory outside this repository. Read the template's `docs/build-any-ai-application.md` in full. Then read the template files that process tells an application to contain.
3. **Compare in creation order.** Using the template's creation order, identify the template paradigms this repository must adopt. Do this analysis to prepare the plan. Do not put the analysis of the current repository into the plan document.
4. **Write the upgrade plan.** Write `docs/upgrades/<YYYY-MM-DD>-template-upgrade.md`. The document is a narrow step-by-step procedure for making this repository conform to the template. It does not report the current state of this repository. Leave the plan untracked. Tell the operator they can explicitly add it, and its `docs/README.md` inventory row, when they want it in the repository. Before the plan adds or changes a skill, run the overlap and conformance review for it against this repository's `process/` files; a skill with a `Conflicts` verdict stays out of the plan's edits, and the plan names it with its process and task. When the template's processes are made of tasks and this repository's are still written in stages (`## Stages`, `### Stage N:`, including `#### Implementing Skills`), the plan converts each process straight to tasks under the conversion rule in `formats/system/process.md` (Converting a stage-based process), with no condition of `#### Entry Criteria` lost; moves each `Automation: Recurring (...)` schedule and `Automation: On Trigger (...)` trigger into a `Run` entry in its skill's front matter; and migrates the data: a product `## Onboarding` entry in the `<Process Name>: Stage N: <Name>` form to the task it became, a `process-runs.md` `Responsible` of `Automation` to `Agent`, each `Stage` column to `Task` with its row's value renamed, and each open `system/question-journal.md` row's stage to its task (closed rows keep their value).
5. **Run two subagents in parallel.**
   - One subagent receives the upgrade plan and executes it.
   - A separate fresh-context subagent receives the upgrade plan and the template structure, and writes `tmp/upgrade-review-plan.md`. That subagent does not edit the repository and does not see the implementation chat.
6. **Review and fix.** When both finish, give a final fresh-context subagent the review plan and the resulting diff. It checks the upgrade against the plan and the template structure, and it fixes gaps. It does not add unrelated redesign.
7. **Verify.** Run `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py`. Fix every error those checks report.
8. **Report.** Tell the operator the upgrade is complete, and give the path of the upgrade plan. Name every skill left unchanged for a `Conflicts` verdict, with its process and task, as a process change to make first through `improve-process`.

## Writes

- `docs/upgrades/<YYYY-MM-DD>-template-upgrade.md`, left untracked until the operator explicitly adds it.
- The repository files the upgrade plan names.
- `tmp/upgrade-review-plan.md`.

## Stops when

The preflight stops the run because the worktree is dirty or the template cannot be cloned, or the final review subagent has finished, both verification commands pass, and the operator has been told the upgrade is complete.

## Never

- Never discard uncommitted work to clear the preflight.
- Never write a current-state report into the upgrade plan.
- Never let the implementing context perform the final review.
- Never apply a skill change that conflicts with a process this repository defines; the process changes first.
- Never store template credentials or this repository's secrets in the plan or the temporary clone notes.
- Never delete client, system, or history records as a way to make the tree match the template. Archive or retire them by the repository's own rules.
