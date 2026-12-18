# AGENTS.md — scripts/

The programs here enforce the repository mechanically.

- `check.py` reports findings and does not edit a governed document.
- `setup-scripts.py` manages vendor skill symlinks and writes the agent permission settings of the vendor `AGENTS.md` names (for Claude, `.claude/settings.json`) from the `## Agent Permissions` of the `Active` records in `system/external-systems.md`. It does not edit a skill or a governed document. The permission mapping, the deny list, and the drift check live once in `check.py`, which `setup-scripts.py` imports.
- Keep scripts on the Python standard library.
- When a format, process, inventory, or reference rule changes, update `check.py` in the same change.
- When a script is added or renamed, update `scripts/README.md` in the same change.
- Regression tests live in `scripts/tests/`. They are not inventoried scripts.
- Do not put credentials in a script, a fixture, or a test output that gets committed.
