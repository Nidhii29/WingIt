from flask import Flask, jsonify, request, render_template, redirect, url_for, session
import sqlite3
import os
from datetime import datetime
import requests

app = Flask(__name__)
app.secret_key = 'wingit_command_override_2026' 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'airline.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# --- SECURE FRONTEND ROUTES ---

@app.route('/')
def home():
    # If they are already logged in, skip the login screen
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    conn = get_db_connection()
    # Check if the user exists in our new table
    user = conn.execute('SELECT * FROM Users WHERE username = ? AND password = ?', (username, password)).fetchone()
    conn.close()

    if user:
        # Create the secure session
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['role'] = user['role']
        return redirect(url_for('dashboard'))
    else:
        return "ACCESS DENIED: Invalid ID or Access Key.", 401

# --- NEW SIGNUP ROUTE ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')

        conn = get_db_connection()
        try:
            # 1. Add to Users table for login access
            conn.execute('INSERT INTO Users (username, password, role) VALUES (?, ?, ?)', 
                         (username, password, role))
            
            # 2. Automatically create a matching Crew profile
            # We strip 'pilot_' to get a clean name for the dashboard
            display_name = username.replace('pilot_', '').capitalize()
            conn.execute('INSERT INTO Crew (Name, Role, BaseCity, airline_id) VALUES (?, ?, ?, ?)', 
                         (display_name, 'First Officer', 'Unknown', 1))
            
            conn.commit()
            return redirect(url_for('home')) # Send them to login after success
        except sqlite3.IntegrityError:
            return "ID already exists. Try another one.", 400
        finally:
            conn.close()
            
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear() # Wipes the secure session
    return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    # Kick them out if they try to type the URL without logging in
    if 'username' not in session:
        return redirect(url_for('home'))
    
    # We pass the role and username to the HTML so the page can adapt
    return render_template('dashboard.html', role=session.get('role'), username=session.get('username'))

@app.route('/add-layover', methods=['GET', 'POST'])
def add_layover_page():
    # SECURITY PROTOCOL: Block Pilots from scheduling
    if session.get('role') != 'Admin':
        return "ACCESS DENIED: Administrator clearance required to schedule logs.", 403

    if request.method == 'POST':
        crew_id = request.form.get('crew_id')
        hotel_id = request.form.get('hotel_id')
        check_in = request.form.get('check_in')
        check_out = request.form.get('check_out')
        
        conn = get_db_connection()
        try:
            hotel = conn.execute('SELECT DailyRate FROM Hotels WHERE HotelID = ?', (hotel_id,)).fetchone()
            d1 = datetime.strptime(check_in, "%Y-%m-%d")
            d2 = datetime.strptime(check_out, "%Y-%m-%d")
            nights = (d2 - d1).days
            total_allowance = nights * hotel['DailyRate']

            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO Layovers (CrewID, HotelID, CheckInDate, CheckOutDate, TotalAllowance) 
                VALUES (?, ?, ?, ?, ?)
            ''', (crew_id, hotel_id, check_in, check_out, total_allowance))
            
            cursor.execute('''
                INSERT INTO Payments (layover_id, amount_paid, payment_status)
                VALUES (?, ?, 'Pending')
            ''', (cursor.lastrowid, total_allowance))
            
            conn.commit()
        except Exception as e:
            print(f"Error: {e}")
            conn.rollback()
        finally:
            conn.close()
        return redirect(url_for('dashboard'))
    return render_template('add_layover.html')

# --- DATA API ---
@app.route('/api/layovers')
def get_layovers():
    conn = get_db_connection()
    query = '''
    SELECT 
        c.Name AS CrewName,
        a.airline_name AS Airline,
        h.HotelName,
        h.City,
        l.TotalAllowance,
        p.payment_status AS Status
    FROM Layovers l
    JOIN Crew c ON l.CrewID = c.CrewID
    JOIN Airlines a ON c.airline_id = a.airline_id
    JOIN Hotels h ON l.HotelID = h.HotelID
    LEFT JOIN Payments p ON l.LayoverID = p.layover_id
    '''
    # (Keep your Pilot filtering logic here if you want it to remain personalized)
    if session.get('role') == 'Pilot':
        current_pilot_name = session.get('username').replace('pilot_', '').capitalize()
        query += f" WHERE c.Name LIKE '%{current_pilot_name}%'"
    
    layovers = conn.execute(query).fetchall()
    conn.close()
    return jsonify([dict(row) for row in layovers])

@app.route('/api/live-radar')
def get_live_radar():
    try:
        url = "https://opensky-network.org/api/states/all?lamin=5.0&lomin=50.0&lamax=35.0&lomax=95.0"
        # Adding a fake User-Agent header sometimes helps prevent getting blocked by basic security checks
        headers = {'User-Agent': 'WingIt_Command_Center_Demo/1.0'}
        response = requests.get(url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            flights = []
            if data and data.get('states'):
                for state in data['states']:
                    if not state[8] and state[1].strip():
                        flights.append({
                            'callsign': state[1].strip(),
                            'country': state[2],
                            'altitude': f"{int(state[7])}m" if state[7] else "N/A",
                            'velocity': f"{int(state[9] * 3.6)} km/h" if state[9] else "N/A"
                        })
                        if len(flights) >= 8: break
            return jsonify(flights)
        else:
            # If they block us, intentionally trigger the "except" block below
            print(f"OpenSky API rejected request with status: {response.status_code}")
            raise Exception("API Rate Limited or Offline")

    except Exception as e:
        print(f"Radar Fallback Triggered: {e}")
        return jsonify([
            {'callsign': 'UAE422', 'country': 'United Arab Emirates', 'altitude': '10972m', 'velocity': '890 km/h'},
            {'callsign': 'AIC101', 'country': 'India', 'altitude': '10363m', 'velocity': '850 km/h'},
            {'callsign': 'SIA333', 'country': 'Singapore', 'altitude': '11277m', 'velocity': '910 km/h'},
            {'callsign': 'IGO6621', 'country': 'India', 'altitude': '9450m', 'velocity': '780 km/h'},
            {'callsign': 'BAW119', 'country': 'United Kingdom', 'altitude': '10668m', 'velocity': '875 km/h'}
        ])

@app.route('/api/recommend-hotel/<int:crew_id>')
def recommend_hotel(crew_id):
    conn = get_db_connection()
    
    # 1. Fetch the Crew's home base to minimize travel fatigue
    crew = conn.execute('SELECT BaseCity FROM Crew WHERE CrewID = ?', (crew_id,)).fetchone()
    if not crew:
        return jsonify({"error": "Crew member not found"}), 404
    
    base_city = crew['BaseCity']
    hotels = conn.execute('SELECT * FROM Hotels').fetchall()
    
    recommendations = []
    for hotel in hotels:
        # AI Logic
        # We start with the daily rate (Lower cost is better)
        score = hotel['DailyRate']
        
        # LOGISTICS PENALTY: 
        # If the hotel is NOT in the crew's base city, we add a "fatigue penalty"
        # This simulates the extra cost/time of transport
        if hotel['City'] != base_city:
            score += 5000  # Penalty of 5000 Rupees for out-of-city stay
            
        recommendations.append({
            'HotelID': hotel['HotelID'],
            'HotelName': hotel['HotelName'],
            'Score': score,
            'Reason': "Cost & Logistic Optimized" if score < 15000 else "Premium Choice"
        })
    
    # Sort so the best (lowest) score is first
    recommendations.sort(key=lambda x: x['Score'])
    
    conn.close()
    return jsonify(recommendations[0]) # Return the #1 AI-ranked hotel

if __name__ == '__main__':
    app.run(debug=True, port=5001)