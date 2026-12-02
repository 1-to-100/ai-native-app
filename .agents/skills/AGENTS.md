# AGENTS.md — skills/

The folders here are the procedural skills agents execute. Each skill is `.agents/skills/<name>/SKILL.md`.

- A skill has YAML front matter with `name` equal to the folder name, a non-empty `description`, and `roles`, a comma-separated list of `Active` role slugs from `system/user-roles.md` that can use it (for example `roles: system-administrator, sales`), and `summary`, one sentence of at most 25 words saying what the skill does, then `## When to use`, `## Inputs`, `## Reads`, `## Procedure`, `## Writes`, `## Stops when`, and `## Never`.
- A skill executes a stage of a process defined in a lifecycle stage file under `process/`, or a shipped procedure that carries its own stage rules. It does not restate the format schema or quietly widen the process.
- When a skill and a format disagree, the format wins. Update the skill, or change the format first through `improve-process`.
- Add, rename, or remove a skill only together with a row in `.agents/skills/README.md` and a run of `python3 scripts/setup-scripts.py`.
- A skill that writes a governed data file sets `updated` and `updated_by` to the human operator's email.
- Cite a process stage by its name, not its number, and cite a format's version only where required, in which case it must match that format's `format_version`. `scripts/check.py` warns otherwise.
- Every skill declares the roles that can use it. `scripts/check.py` errors when `roles` is missing, empty, unknown, or names a `Retired` role, and warns when a skill implements a stage and none of that stage's owning roles is in its `roles`. Roles list no skills; the skill is the single place the binding lives.
- A process names at most one master **Process Skill** (`## Process Skill`) and each stage names exactly one **Stage Skill** (`#### Stage Skill`). A Process Skill tracks a process's runs across operators with the modes `open`, `resume`, and `status` (a `## Modes` section naming each), and a `## Progress Record` section naming where progress is kept and, per run, the current stage, the last operator, the last action date, the next step, and the terminal path reached. `whats-next` stays the cross-process list of what is due for a user; a Process Skill is the per-process view.
- A new skill must not repeat an existing one: prefer adding a mode to the existing skill. Creating one requires the overlap review in `improve-process`, `upgrade-app`, `setup-application`, or `add-to-backlog`, and the operator's confirmation that no existing skill fits.
- Do not store credentials in a skill, a prompt example, or a file the skill writes.
