import sqlite3
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'airline.db')

def inject_dummy_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Injecting flight logs into database...")

    # A list of fake layovers (CrewID, HotelID, CheckIn, CheckOut)
    # Assuming IDs 1, 2, and 3 exist in your Crew and Hotels tables
    logs = [
        (1, 1, '2026-04-15', '2026-04-18'),
        (2, 2, '2026-04-16', '2026-04-17'),
        (3, 1, '2026-04-20', '2026-04-24'),
        (1, 2, '2026-04-25', '2026-04-26'),
        (2, 1, '2026-04-28', '2026-05-02')
    ]

    for log in logs:
        try:
            # Get hotel rate to calculate allowance
            hotel = conn.execute('SELECT DailyRate FROM Hotels WHERE HotelID = ?', (log[1],)).fetchone()
            if not hotel: continue
            
            d1 = datetime.strptime(log[2], "%Y-%m-%d")
            d2 = datetime.strptime(log[3], "%Y-%m-%d")
            total_allowance = (d2 - d1).days * hotel[0]

            cursor.execute('''
                INSERT INTO Layovers (CrewID, HotelID, CheckInDate, CheckOutDate, TotalAllowance) 
                VALUES (?, ?, ?, ?, ?)
            ''', (log[0], log[1], log[2], log[3], total_allowance))
            
            cursor.execute('''
                INSERT INTO Payments (layover_id, amount_paid, payment_status)
                VALUES (?, ?, 'Processed')
            ''', (cursor.lastrowid, total_allowance))
        except Exception as e:
            print(f"Skipped a log due to error: {e}")

    conn.commit()
    conn.close()
    print("Database updated! Refresh your dashboard.")

if __name__ == '__main__':
    inject_dummy_data()