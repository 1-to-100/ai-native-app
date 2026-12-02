# Scripts — inventory

Read this before running a script. `check.py` only reports and never edits a document. `setup-scripts.py` only manages skill exposure symlinks for the chosen AI environment and never edits a skill or document.

| Script | Does | Run |
| --- | --- | --- |
| [`setup-scripts.py`](setup-scripts.py) | Wires and verifies skill exposure for the repository's target AI environment (`Claude`, `OpenAI`, or `Gemini`). Reads `# Target AI Environment` -> `## Vendor` from `AGENTS.md` by default, or accepts `--env claude\|openai\|gemini`. For `Claude`, creates `.claude/skills/<name>` as a relative symlink to `../../.agents/skills/<name>` so every skill is a `/<name>` slash command. For `OpenAI`, verifies `.agents/skills/<name>/SKILL.md` and `AGENTS.md` are in place natively. For `Gemini`, creates `.gemini/skills/<name>` symlinks and links `GEMINI.md` to `AGENTS.md`. Also verifies every `SKILL.md` has valid front matter (`name` matching folder name and `description`). | `python3 scripts/setup-scripts.py` after adding, renaming, or removing a skill; `python3 scripts/setup-scripts.py --env <claude\|openai\|gemini>` when configuring the target AI environment; `python3 scripts/setup-scripts.py --check` to report only (exits non-zero on any problem). |
| [`check.py`](check.py) | Lints the entire repository against its contracts: root `AGENTS.md` against `formats/system/global-context.md`; every lifecycle stage file in `process/` against `formats/system/process.md` (unique process names, stage owners and supervisor roles resolving to `Active` roles, Automation rules); every namespaced format contract under `formats/system/`, `formats/clients/`, and `formats/external/`; directory inventories against the files on disk; every required record in `system/`; the optional `system/products-and-services.md`; every client folder against `formats/clients/client.md`, `formats/clients/open-items.md` (in-flight runs resolving to defined processes and stages, plus issues), `formats/clients/decision-log.md`, and the optional `formats/clients/order-form.md`; cross-record references; `WARN` findings for a format-version citation that disagrees with the cited format and for a numbered stage citation; and staged git changes via `--staged`. The standard run checks the framework and only the client folders changed since the remote main branch (every client when an input every client lints against changed, or when git cannot say), and prints a `scope:` line saying so. Prints one line per finding as `ERROR` or `WARN` and exits non-zero on any error. | `python3 scripts/check.py` for the framework and changed clients; `python3 scripts/check.py --all` for the whole repository at merge; `python3 scripts/check.py --framework` for no client folder; `--today YYYY-MM-DD` or the `AINATIVE_TODAY` variable (test use only; empty counts as unset, a malformed value exits with a one-line error) simulates today's date, and with neither every script uses the real date; `python3 scripts/check.py <client-slug>` for one client folder; `python3 scripts/check.py --staged` before committing modified system or client documents. |
| [`run-tests.py`](run-tests.py) | Runs the `check.py` regression tests in parallel, one `unittest` process per shard, and prints a combined result. The test that lints the live repository is skipped unless `--full` is given. `--workers N` sets the shard count. `--today YYYY-MM-DD` simulates the date for every worker. | `python3 scripts/run-tests.py`; `python3 scripts/run-tests.py --full` at merge. |

Requirements: Python 3.9 or later, standard library only.

Regression tests for `check.py` live in `scripts/tests/` and are not inventory scripts. Run them with `python3 scripts/run-tests.py`.

## When to run

- At the end of every skill, as each `SKILL.md` specifies.
- Before every commit (`python3 scripts/check.py` and `python3 scripts/setup-scripts.py --check`). The full run (`python3 scripts/check.py --all` and `python3 scripts/run-tests.py --full`) is the exception, run at merge.
- In CI on every pull request (a failing check blocks the merge).

## Adding a script

Keep it standard-library Python, read-only on governed documents, and add a row to the table above in the same commit. The inventory and the directory must always agree.
