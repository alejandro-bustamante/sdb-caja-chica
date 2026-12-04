# Getting started

A first walk through the app: from opening it to recording a sale and reading the
balance.

## 1. Open the app and say who you are

The first screen asks **"¿Quién está trabajando ahora?"**. Pick your name. If
your name is not there, use the small link below the card to create a user — the
name is the only thing the app asks for, and there are no passwords.

Your name stays visible in the bar at the top of every screen, so you can always
tell which person the next record will be attributed to. To hand the computer to
someone else, use the logout action at the right end of that bar.

## 2. Tell the app how much cash is in the drawer

A brand-new ledger asks once for the money already in the drawer. Type the amount
and confirm, or choose **"Empezar con $ 0"** if the drawer is empty. This is asked
only once per ledger, and it is what makes the balance correct from the first
day.

## 3. The number that matters

At the top of every screen is the balance banner: **disponible total**, split
into efectivo and QR. It is always computed from what has been recorded — sales,
collections, expenses and the opening cash — never typed in by hand.

## 4. Load your catalog

Open **Catálogo** and add your products with their current price. From then on,
a sale line offers the product with that price already filled in. When a price
changes, use the price action on the product: the app keeps every previous price,
so old sales still show what was really charged.

## 5. Record a sale

Open **Ventas**:

1. Pick a product, set the quantity, and add it to the cart. Repeat for each
   line.
2. Enter the money received: the full amount as cash, as QR, or split between
   both. The app shows what is still missing and refuses to save until the two
   amounts add up.
3. Saving the sale lowers stock and raises the balance immediately.

Two variations:

- **Fiado (credit):** turn on "Venta a crédito (fiado)", enter the customer's
  name (and a note if you want) and save. No money enters the register, stock
  still goes down, and the sale appears in **Fiado** until it is paid.
- **A one-off price:** each cart line has a small secondary control to change the
  price just for that line. Use it for a discount or a special price; the line is
  marked so the change is visible later.

A sale from today can be edited or voided from the list. Both keep history: the
previous version stays readable in the audit trail.

## 6. Restock and expenses

- **Reponer stock** records what arrived: the products and quantities, and — if
  you paid for it from the register — that amount too, in cash or QR. Stock goes
  up and the balance goes down.
- **Gastos** records any other expense: a description and the amount, in cash, QR
  or split.

## 7. Collect a fiado

Open **Fiado** to see who owes what. **"Marcar pagado"** settles the whole debt in
one click. If the customer pays only part of it, open "Abono parcial", type the
amount and confirm; the debt stays open with the new outstanding balance.

## 8. Count the cash

At the end of the day, open **Arqueo**, count the drawer and type the amount. The
app compares it with what it expects and tells you whether the cash matches,
is short or is over. That result is recorded as it is: it is a snapshot, and the
app never "corrects" a past count.

## 9. Export and review

- **Exportar** produces an Excel workbook for a date range (sales, expenses,
  debts, balance and audit sheets). See
  `docs/user/reference/excel-workbook.md`.
- **Auditoría** shows who changed what and when, filterable by period, person,
  category and change type — and exportable as it is filtered.

## 10. Keep the data safe

The ledger is a single file on this computer, and the app copies it once a day
into a `backups` folder next to it. From the menu you can also:

- **Copiar respaldo** — make an extra copy right now, in the same folder (before
  a big change, for example).
- **Abrir ledger archivado…** — look at an old ledger file without touching it.
- **Archivar y empezar un nuevo libro** — start a fresh ledger and leave the
  current file untouched. See
  `docs/user/how-to/archive-and-start-a-new-ledger.md` before using it.
