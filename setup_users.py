import sqlite3
import os

# Connect to your existing database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'airline.db')

def setup_users():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Initiating Database Upgrade...")

    # Create the new Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, -- Note: In a production app, we would hash this!
            role TEXT CHECK (role IN ('Admin', 'Pilot')) NOT NULL
        )
    ''')

    # Add our two test accounts
    try:
        # The Admin (You/Dispatcher)
        cursor.execute("INSERT INTO Users (username, password, role) VALUES ('admin_nidhi', 'wingit2026', 'Admin')")
        # The Pilot (Yuvi)
        cursor.execute("INSERT INTO Users (username, password, role) VALUES ('pilot_yuvi', 'flight123', 'Pilot')")
        
        conn.commit()
        print("Success: Added 'admin_nidhi' (Admin) and 'pilot_yuvi' (Pilot).")
    except sqlite3.IntegrityError:
        print("Users already exist in the system. Ready to proceed!")

    conn.close()

if __name__ == '__main__':
    setup_users()