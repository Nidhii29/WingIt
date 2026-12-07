import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'airline.db')

def recruit_crew():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Recruiting new pilots and crew...")

    # Name, Role, BaseCity, Airline_ID (1=Emirates, 2=Air India)
    new_crew = [
        ('Capt. Sharma', 'Captain', 'Delhi', 2),
        ('FO Aisha', 'First Officer', 'Mumbai', 2),
        ('Capt. Reynolds', 'Captain', 'Dubai', 1),
        ('FO Davis', 'First Officer', 'London', 1),
        ('CC Maya', 'Cabin Crew', 'Bengaluru', 2),
        ('CC Tariq', 'Cabin Crew', 'Dubai', 1)
    ]

    try:
        cursor.executemany("INSERT INTO Crew (Name, Role, BaseCity, airline_id) VALUES (?, ?, ?, ?)", new_crew)
        conn.commit()
        print("Success! You now have 8 total crew members in the system.")
        print("Now you can use Crew IDs 1 through 8 when making New Logs!")
    except Exception as e:
        print(f"Error: {e}")

    conn.close()

if __name__ == '__main__':
    recruit_crew()