import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "smart_donation.db")


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(20) NOT NULL,
    phone         VARCHAR(20),
    address       TEXT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS organizations (
    org_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    org_name       VARCHAR(150) NOT NULL,
    org_type       VARCHAR(50) NOT NULL,
    address        TEXT NOT NULL,
    contact_person VARCHAR(100),
    contact_phone  VARCHAR(20),
    email          VARCHAR(100),
    capacity       INTEGER,
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS donations (
    donation_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id       INTEGER NOT NULL,
    org_id         INTEGER,
    donation_type  VARCHAR(20) NOT NULL,
    description    TEXT,
    quantity       REAL,
    unit           VARCHAR(20),
    status         VARCHAR(20) NOT NULL DEFAULT 'pending',
    contact_phone  VARCHAR(20),
    pickup_address TEXT NOT NULL,
    pickup_time    DATETIME,
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (donor_id) REFERENCES users(user_id),
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

CREATE TABLE IF NOT EXISTS donation_items (
    item_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id   INTEGER NOT NULL,
    item_category VARCHAR(100) NOT NULL,
    quantity      REAL,
    unit          VARCHAR(20),
    FOREIGN KEY (donation_id) REFERENCES donations(donation_id)
);

CREATE TABLE IF NOT EXISTS volunteers (
    volunteer_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    area            VARCHAR(100),
    availability    VARCHAR(100),
    assigned_org_id INTEGER,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (assigned_org_id) REFERENCES organizations(org_id)
);

CREATE TABLE IF NOT EXISTS beneficiaries (
    beneficiary_id INTEGER PRIMARY KEY AUTOINCREMENT,
    org_id         INTEGER NOT NULL,
    name_or_group  VARCHAR(150),
    age_group      VARCHAR(50),
    count          INTEGER NOT NULL,
    last_served_at DATETIME,
    FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);
"""


def init_db():
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE}")


if __name__ == "__main__":
    init_db()

