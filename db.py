import sqlite3
from datetime import datetime

DB = "enbla.db"

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    c = conn()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        tg_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        phone TEXT,
        bet_id TEXT UNIQUE,
        balance REAL DEFAULT 0,
        referrals INTEGER DEFAULT 0,
        invited_by INTEGER,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS transactions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tg_id INTEGER,
        type TEXT,
        amount REAL,
        method TEXT,
        agent TEXT,
        agent_id TEXT,
        phone TEXT,
        status TEXT DEFAULT 'pending',
        created_at TEXT,
        processed_at TEXT
    );

    CREATE TABLE IF NOT EXISTS agents(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        agent_id TEXT UNIQUE,
        name TEXT,
        created_at TEXT
    );
    """)
    # Insert 4 agents
    agents = [
        ('@awetfsehaye1', 'AG001', 'Agent A'),
        ('@awetfsehaye', 'AG002', 'Agent B'),
        ('@Enblabet', 'AG003', 'Agent C'),
        ('@Aaron_The_KV', 'AG004', 'Agent D')
    ]
    for a in agents:
        c.execute("INSERT OR IGNORE INTO agents(username, agent_id, name, created_at) VALUES(?,?,?,?)",
                  (a[0], a[1], a[2], now()))
    c.commit()
    c.close()

def now():
    return datetime.now().isoformat()

def get_user(tg_id):
    c = conn()
    r = c.execute("SELECT * FROM users WHERE tg_id=?", (tg_id,)).fetchone()
    c.close()
    return r

def create_user(tg_id, username, first_name, phone, bet_id):
    c = conn()
    c.execute(
        "INSERT OR REPLACE INTO users(tg_id, username, first_name, phone, bet_id, created_at) VALUES(?,?,?,?,?,?)",
        (tg_id, username or "", first_name or "", phone, bet_id, now())
    )
    c.commit()
    c.close()

def update_phone(tg_id, phone):
    c = conn()
    c.execute("UPDATE users SET phone=? WHERE tg_id=?", (phone, tg_id))
    c.commit()
    c.close()

def add_balance(tg_id, amount):
    c = conn()
    c.execute("UPDATE users SET balance = balance + ? WHERE tg_id=?", (amount, tg_id))
    c.commit()
    c.close()

def deduct_balance(tg_id, amount):
    c = conn()
    c.execute("UPDATE users SET balance = balance - ? WHERE tg_id=?", (amount, tg_id))
    c.commit()
    c.close()

def get_agents():
    c = conn()
    r = c.execute("SELECT * FROM agents").fetchall()
    c.close()
    return r

def add_transaction(tg_id, type_, amount, method, agent, agent_id, phone):
    c = conn()
    c.execute(
        "INSERT INTO transactions(tg_id, type, amount, method, agent, agent_id, phone, status, created_at) VALUES(?,?,?,?,?,?,?,?,?)",
        (tg_id, type_, amount, method, agent, agent_id, phone, 'pending', now())
    )
    tid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit()
    c.close()
    return tid

def approve_transaction(tid, admin_id=0):
    c = conn()
    t = c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone()
    if not t or t["status"] != "pending":
        c.close()
        return None
    c.execute("UPDATE transactions SET status='approved', processed_at=? WHERE id=?", (now(), tid))
    if t["type"] == "deposit":
        c.execute("UPDATE users SET balance = balance + ? WHERE tg_id=?", (t["amount"], t["tg_id"]))
    c.commit()
    c.close()
    return t

def reject_transaction(tid):
    c = conn()
    t = c.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone()
    if not t or t["status"] != "pending":
        c.close()
        return None
    c.execute("UPDATE transactions SET status='rejected', processed_at=? WHERE id=?", (now(), tid))
    c.commit()
    c.close()
    return t

def get_user_transactions(tg_id, limit=20):
    c = conn()
    r = c.execute("SELECT * FROM transactions WHERE tg_id=? ORDER BY id DESC LIMIT ?", (tg_id, limit)).fetchall()
    c.close()
    return r

def get_pending_transactions():
    c = conn()
    r = c.execute("SELECT * FROM transactions WHERE status='pending' ORDER BY id DESC").fetchall()
    c.close()
    return r
