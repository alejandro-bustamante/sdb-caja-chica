# Archive the ledger and start a new one

> What the "Archivar y empezar un nuevo libro" action does, what it keeps, and
> how to look at an old ledger afterwards.

## When to use it

The app keeps one continuous ledger; it never splits by itself, not even at the
end of a year. Use this action only when you deliberately want a new book — for
example at the start of a new business year, or when handing the shop over — and
you are happy that the current numbers stop being part of the live file.

There is no undo. The data is not deleted, but the running app moves on.

## Before you start

1. Make a copy with **Copiar respaldo** from the menu. It creates a timestamped
   file next to the ledger (`ledger_backup_<date>_<time>.db`).
2. Make sure everyone has finished what they were recording; the action happens
   immediately.

## What the action does

1. It leaves the current file exactly where it is, untouched and complete.
2. It creates a new, empty ledger file in the same folder, named with the date
   and time (`ledger_YYYYMMDD_HHMMSS.db`).
3. It switches the running app to the new file without a restart: screens empty,
   the balance starts from zero, and the app asks once for the cash already in
   the drawer.

Nothing is copied from the old ledger into the new one. If you want the money
currently in the drawer to appear as the starting point, enter it when the app
asks.

## Looking at an old ledger

Use **Abrir ledger archivado…** and pick the `.db` file. The app shows the old
ledger read-only: all screens, its own balance and the export, with no control
that could change it, and a "SOLO LECTURA" banner so nobody mistakes it for the
live one. **Cerrar ledger archivado** returns to the live ledger.

Opening an archived file never modifies it — not even to update its format. A
file written by a newer version of the app is refused with a clear message
rather than converted.

## Things to avoid

- Do not delete an archived file if you may need to answer a question about that
  period; the app cannot query across two ledgers.
- Do not expect to merge ledgers later: there is no import back from an archive.
  If you need a number from an old period, open it and export it.
