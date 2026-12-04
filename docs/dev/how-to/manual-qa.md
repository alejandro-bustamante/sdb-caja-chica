# Manual QA pass

> How to walk the app by hand before a change that touches a screen, a write
> path or the packaging is considered done. It is the only interactive test this
> project has; automated coverage is described in `guidelines/testing.md`.

## When to run it

- Before merging a change that alters a screen's controls, a write flow, the
  balance, the export, the archive lifecycle or the audit screen.
- Before handing a Windows build to the shop.

Run every section relevant to the change; run all of them before a release.
Record the outcome next to the checklist (passed / issue plus the steps that
reproduce it). Boxes are left unticked by design: this file is the reusable
pass, not a log.

## Setup

Start from a clean development ledger:

```sh
SDB_CAJA_CHICA_DATA_DIR=$(mktemp -d) uv run python -m app.main
```

or delete `dev-data/ledger.db` and run `uv run python -m app.main`.

For the archive and audit sections, use a ledger with history: several products
(created, price changed), restocks (some with a linked expense), cash/QR/credit
sales (some edited, some voided), debt collections (paid in full and partial),
expenses (created, edited, voided) and a few cash counts.

## Nav shell

- [ ] App boots to the user picker ("¿Quién está trabajando ahora?").
- [ ] A brand-new ledger asks once for the cash already in the drawer, and
      offering "$ 0" records the choice so it never asks again.
- [ ] Selecting a user opens a shell with the destinations visible: Ventas,
      Catálogo, Reponer stock, Gastos, Fiado, Arqueo, Exportar, Auditoría.
- [ ] The current-user indicator and the "Disponible total" banner are visible
      on every screen (switch through all of them).
- [ ] The balance banner shows total, efectivo and QR.
- [ ] A $1 sale raises the balance banner by $1 as soon as it is saved.

## Ventas

- [ ] Cash sale, one item: pick product, quantity 1, add, enter the exact cash
      payment, submit. It appears in "Ventas de hoy"; stock and the banner move.
- [ ] Split cash/QR sale: the total must equal cash + QR; when it does not, a
      Spanish hint shows the shortfall and submitting is blocked.
- [ ] Credit sale: enabling "Venta a crédito (fiado)" hides the payment fields
      and requires a customer name; submitting with no payments works, stock
      decreases, the banner does not move.
- [ ] Manual price override: use the secondary price control on a cart line, set
      a different price, confirm. The line shows the override badge and the saved
      sale has `price_manually_overridden = 1`.
- [ ] Adding the same product twice merges its quantities into one line.
- [ ] Edit a sale from today: the cart comes back pre-filled (items, prices,
      payments); change something and submit. A second version exists, the first
      has `superseded_at` set, and stock and balance reflect the edit.
- [ ] Void a sale from today: confirm in the dialog; balance and stock return and
      the sale leaves the list, while its rows remain in the database.
- [ ] Editing or voiding a credit sale that already has collections is rejected
      with a Spanish message.

## Catálogo

- [ ] Create a product (name + price): it appears in the list and in the sale
      product picker.
- [ ] Change a price twice; each dialog shows the previous price, and
      `product_prices` holds all three rows with only the first two superseded.
- [ ] Deactivate a product: it leaves the sale picker but stays in Catálogo with
      its inactive badge; "Mostrar inactivos" reveals it and reactivating brings
      it back.
- [ ] Empty name or a non-numeric price is rejected in Spanish.

## Reponer stock

- [ ] Multi-line batch with an expense: after submitting, exactly one expense
      row (version 1), one batch, its `batch_items`, and one positive
      `stock_movements` row per line exist.
- [ ] A batch with no expense amount is allowed ("Sin gasto vinculado").
- [ ] Stock increases for each product and the banner drops by the expense.
- [ ] The recent list resolves the linked expense through its reference and
      shows its amount and description.

## Gastos

- [ ] Create a plain expense: it appears in the list and reduces the banner.
- [ ] Edit an expense: the form reopens pre-filled and saving adds a version.
- [ ] Void an expense: after confirming, it stops counting toward the balance and
      a soft-deleted row remains.
- [ ] An expense created from Reponer stock shows the "Vinculado a reposición"
      badge; voiding it warns that stock records are unaffected, and after the
      void `stock_movements` are untouched.

## Fiado

- [ ] Open debts show customer, note, total, paid and outstanding.
- [ ] "Marcar pagado" settles a debt in one click, with no dialog and no extra
      field.
- [ ] "Abono parcial" expands, accepts an amount and reduces the outstanding
      balance while the sale stays open; the banner rises by the amount.
- [ ] An abono larger than the outstanding balance is rejected with a clear
      Spanish message.

## Arqueo

- [ ] An exact count shows "La caja cuadra".
- [ ] A lower count shows "Faltan $ X"; a higher one shows "Sobran $ X".
- [ ] The result is prominent right after submitting.
- [ ] The history shows timestamp, user, counted, expected, difference and note,
      and offers no edit or delete affordance.

## Abrir ledger archivado

- [ ] The menu shows three distinct actions: "Copiar respaldo", "Abrir ledger
      archivado…" and "Archivar y empezar un nuevo libro".
- [ ] "Abrir ledger archivado…" accepts any `.db` file, including one outside the
      app's own data folder.
- [ ] The archived ledger's data appears in every screen and the banner shows the
      archived ledger's own balance.
- [ ] The header swaps to a "SOLO LECTURA — <file name>" banner while the balance
      banner stays visible.
- [ ] No write control is visible on any screen: no add/save sale, no edit/void
      icons, no create product or price change, no restock form, no mark paid or
      abono, no record cash count. Lists stay readable.
- [ ] While browsing, the menu offers only "Cerrar ledger archivado".
- [ ] Exporting still works and matches the archived ledger's figures.
- [ ] "Cerrar ledger archivado" restores the live ledger immediately: the user
      bar returns, the balance is the live one, all screens show live data.
- [ ] After the whole open → browse → export → close cycle, the archived file and
      the live file are byte-for-byte unchanged (compare a checksum).
- [ ] Opening the same archived file again works (a fresh temp copy is made).
- [ ] Opening a `.db` written by a newer app version shows "Este archivo
      pertenece a una versión más nueva de la app y no puede abrirse." and leaves
      the file untouched.

## Auditoría

- [ ] The rail shows "Auditoría" after "Exportar".
- [ ] It opens on "Últimas 24 horas" and shows the count line plus the event
      list, newest first, with timestamp, category, change type, user and
      summary.
- [ ] **Tiempo**: each preset changes the list and the count and resets to the
      first page.
- [ ] **Usuario**: "Todos" shows everyone; selecting a user shows only their
      changes (including an inactive user who has history).
- [ ] **Categoría** and **Tipo de cambio**: the chips narrow the list; an empty
      selection behaves like "Todas"; selecting only "Eliminación" shows only
      voided sales and expenses.
- [ ] Combined filters narrow correctly (e.g. one user + Ventas + Edición).
- [ ] With more than 50 matches, "Cargar más" appends the next page without
      duplicates until everything is loaded.
- [ ] Edited or voided rows offer "Ver detalle", showing before → after values;
      voided rows show "Antes de anular:".
- [ ] No summary or detail text mentions `logical_id`, `version`,
      `superseded_at` or `deleted_at`.
- [ ] No create/edit/void/mark-paid control exists on the screen, in a live or an
      archived session.
- [ ] **Exportar**: the general export includes an "Auditoría" sheet for the date
      range, and "Exportar esta vista" produces a one-sheet workbook containing
      exactly the filtered events.

## Windows build

- [ ] A push to `main` (or a `v*` tag) produces a successful `build-windows` job
      that uploads the `sdb-caja-chica-windows` artifact.
- [ ] A push to a feature branch or a pull request runs only the test job.
- [ ] Downloading, extracting and running `sdb_caja_chica.exe` on a Windows
      machine shows the user picker, records a sale and moves the balance.
- [ ] The ledger is created in the user's local app-data folder, not next to the
      executable.
