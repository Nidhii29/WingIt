import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'airline.db')

def add_logins():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # We are adding Juice and Capt. Sharma as users
    # Username, Password, Role
    new_logins = [
        ('pilot_juice', 'juice123', 'Pilot'),
        ('pilot_sharma', 'sharma123', 'Pilot')
    ]

    try:
        cursor.executemany("INSERT INTO Users (username, password, role) VALUES (?, ?, ?)", new_logins)
        conn.commit()
        print("Logins created for Juice and Sharma!")
    except sqlite3.IntegrityError:
        print("Logins already exist.")

    conn.close()

if __name__ == '__main__':
    add_logins()