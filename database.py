import sqlite3

def init_db():
    conn = sqlite3.connect("rgx.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, joined_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, uid TEXT, region TEXT, before_likes INTEGER, after_likes INTEGER, status TEXT, date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)''')
    conn.commit()
    conn.close()

def add_user(user_id, username, first_name):
    import datetime
    conn = sqlite3.connect("rgx.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?,?)", (user_id, username, first_name, str(datetime.datetime.now())))
    conn.commit()
    conn.close()

def add_history(user_id, uid, region, before, after, status):
    import datetime
    conn = sqlite3.connect("rgx.db")
    c = conn.cursor()
    c.execute("INSERT INTO history (user_id, uid, region, before_likes, after_likes, status, date) VALUES (?,?,?,?,?,?,?)",
              (user_id, uid, region, before, after, status, str(datetime.datetime.now())))
    conn.commit()
    conn.close()

def get_history(user_id):
    conn = sqlite3.connect("rgx.db")
    c = conn.cursor()
    c.execute("SELECT uid, region, before_likes, after_likes, status, date FROM history WHERE user_id=? ORDER BY id DESC LIMIT 10", (user_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_stats():
    conn = sqlite3.connect("rgx.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM history")
    total_req = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM history WHERE status='Success'")
    success = c.fetchone()[0]
    conn.close()
    return total_users, total_req, success