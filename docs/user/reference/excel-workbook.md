# The exported workbook

> What each sheet of the Excel export contains, so a file handed to someone else
> can be read without asking. The columns are written with Spanish headers, as
> the shop reads them.

## How it is produced

**Exportar** asks for a date range (both ends included, whole days) and a
destination file. The workbook contains every current record in that range, and
a record is placed by the date of its current version: a voided sale or expense
is not in these sheets, and an edited one appears once. The **Auditoría** sheet
is the exception — it is the list of changes, so it shows edits and voids.

"Exportar esta vista" on the Auditoría screen produces a single-sheet workbook
with exactly the filters active on that screen.

## Ventas (sales)

One row per sale line.

| Column | Content |
|---|---|
| Fecha | Date and time of the sale. |
| Producto | Product name as sold. |
| Cantidad | Quantity on the line. |
| Precio unitario | Price applied to that line (the one charged, not today's catalog price). |
| Total línea | Quantity × unit price. |
| Efectivo | Cash paid on that sale (repeated on each of its lines). |
| QR | QR paid on that sale (repeated on each of its lines). |
| Crédito | Sí / No — whether the sale was on credit. |
| Cliente | Customer name, for a credit sale. |
| Nota | The sale's note, when one was written. |

## Gastos (expenses)

One row per expense.

| Column | Content |
|---|---|
| Fecha | Date and time. |
| Descripción | The description typed when it was recorded. |
| Usuario | Who recorded it. |
| Efectivo | Cash part of the payment. |
| QR | QR part of the payment. |
| Total | Total amount of the expense. |
| Vinculado a reposición | Sí / No — whether the expense paid for a restock batch. |

## Deudas (debts)

One row per credit sale in the range.

| Column | Content |
|---|---|
| Cliente | Customer name. |
| Nota | The note written on the sale. |
| Total | Total of the sale. |
| Pagado | Everything collected against it, including after the range ends. |
| Pendiente | Total − Pagado. |
| Estado | Abierta / Saldada. |
| Fecha | Date and time of the sale. |

## Resumen saldo (balance summary)

A single reconciling statement, not a table of transactions. It reads top to
bottom:

1. Saldo inicial de caja — the one-time amount entered at onboarding.
2. Saldo al inicio del período — the available balance just before the range.
3. Ventas en efectivo, Ventas por QR, Cobros de fiado, Gastos en efectivo,
   Gastos por QR — the period's movements.
4. Neto del período — the movements added up (emphasised).
5. Efectivo disponible al cierre, QR disponible al cierre, Disponible total al
   cierre — the closing balances, identical to the app's banner at the end of the
   range (total emphasised).

*Saldo al inicio del período + Neto del período = Disponible total al cierre*
holds exactly, which makes the sheet usable as a month-end check.

## Auditoría (audit)

One row per change in the range, across every category.

| Column | Content |
|---|---|
| Categoría | Ventas, Catálogo, Reposición, Gastos, Fiado or Arqueo. |
| Tipo de cambio | Registro, Edición or Eliminación. |
| Fecha | Date and time of the change. |
| Usuario | Who made it. |
| Detalle | The same sentence the Auditoría screen shows ("Venta editada por Ana — $30.00"). |

The workbook reads the same data the screens show, so for the same range it
cannot disagree with them; if a figure surprises you, check the range first and
then use the Auditoría sheet to see what changed and who changed it.
