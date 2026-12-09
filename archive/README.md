# Archive — inventory

Nothing in this repository is ever deleted. When a client, entity, or shared catalog item is retired, its folder or file is moved here unchanged so historical references and institutional memory stay intact.

To retire a client folder `clients/<slug>/`, move it to `archive/<slug>/` and add a one-line `ARCHIVED.md` inside giving the retirement date (`YYYY-MM-DD`), the operator email, and the reason.

A client who exits is archived by `update-client-engagement` in `exit` mode: `ARCHIVED.md` gives the date, the operator email, and the client's stated reason from the `client.md` Exit Reasons, and the client's `clients/README.md` row becomes `Archived`.

To retire a product, move `system/products/<slug>.md` unchanged to `archive/products/<slug>.md`, remove its row from `system/products/README.md`, and add a row to the table below. A client's existing contracted line may still name it.

| Archived Item | Retired Date | Reason |
| --- | --- | --- |
| `None` | — | — |
