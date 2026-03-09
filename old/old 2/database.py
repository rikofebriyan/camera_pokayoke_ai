
# database.py
import sqlite3

def init():

    conn=sqlite3.connect("history.db")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS history(
        time DATETIME DEFAULT CURRENT_TIMESTAMP,
        step INT
    )
    """)

    conn.commit()
    conn.close()

def save(step):

    conn=sqlite3.connect("history.db")

    conn.execute(
        "INSERT INTO history(step) VALUES(?)",
        (step,)
    )

    conn.commit()
    conn.close()