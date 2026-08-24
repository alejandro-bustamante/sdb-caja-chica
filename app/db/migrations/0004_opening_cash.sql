-- 0004_opening_cash: one-time initial cash entry for a brand-new ledger
-- (onboarding). The money already in the drawer when the shop starts using
-- the app must live in a ledger table, never as an overwritable cached value
-- (AGENTS.md §1), so available cash = opening cash + cash sales + collected
-- debt payments - cash expenses.
--
-- The table is append-only and write-once by convention: the onboarding flow
-- inserts exactly one row per ledger (amount 0 means "started empty") and no
-- runtime path ever UPDATEs or DELETEs from it.

CREATE TABLE IF NOT EXISTS opening_cash (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    amount    INTEGER NOT NULL CHECK (amount >= 0),
    timestamp INTEGER NOT NULL,
    user_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    note      TEXT
);
