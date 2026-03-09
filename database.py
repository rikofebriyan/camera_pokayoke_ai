import sqlite3

DB="history.db"

def init():

    conn = sqlite3.connect(DB)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS history(
        time DATETIME DEFAULT CURRENT_TIMESTAMP,
        step INT
    )
    """)

    conn.commit()
    conn.close()


def save(step):

    conn = sqlite3.connect(DB)

    conn.execute(
        "INSERT INTO history(step) VALUES(?)",
        (step,)
    )

    conn.commit()
    conn.close()