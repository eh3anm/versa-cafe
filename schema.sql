-- VersCafe DB schema
-- Note: We intentionally avoid DROP TABLE to keep existing data safe.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS user
(
    ID        INTEGER PRIMARY KEY AUTOINCREMENT,
    FirstName TEXT NOT NULL,
    LastName  TEXT NOT NULL,
    Phone     TEXT NOT NULL,
    CreatedAt TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS menu
(
    ID          INTEGER PRIMARY KEY AUTOINCREMENT,
    Name        TEXT NOT NULL,
    Price       INTEGER NOT NULL DEFAULT 0,
    Category    TEXT NOT NULL DEFAULT 'عمومی',
    IsAvailable INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS checkout
(
    ID         INTEGER PRIMARY KEY AUTOINCREMENT,
    UserID     INTEGER NOT NULL,
    quantity   INTEGER NOT NULL DEFAULT 1,
    ItemID     INTEGER NOT NULL,
    ItemPrice  INTEGER NOT NULL,
    TotalPrice INTEGER NOT NULL,
    Status     TEXT NOT NULL DEFAULT 'در انتظار',
    Notes      TEXT,
    CreatedAt  TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (UserID) REFERENCES user (ID) ON DELETE CASCADE,
    FOREIGN KEY (ItemID) REFERENCES menu (ID) ON DELETE CASCADE
);
