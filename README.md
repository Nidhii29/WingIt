# WingIt — Aviation Crew & Layover Management System

Full-stack aviation logistics web application built with **Python (Flask)**, **SQLite (3NF)**, **HTML5/CSS3/JavaScript**, and the **OpenSky REST API**.

### Key Features
* **3rd Normal Form (3NF) Relational Schema:** Normalized tables across `Airlines`, `Crew`, `Hotels`, `Layovers`, and `Payments` to eliminate data redundancy and enforce referential integrity.
* **Role-Based Access Control (RBAC):** Dedicated authentication and dashboard workflows for **Admins** (fleet/layover scheduling, crew assignment, hotel allocation) and **Pilots** (assigned flight schedules, layover details, allowance tracking).
* **Automated Per-Diem Calculations:** Dynamically computes crew layover allowances in Indian Rupees (₹) based on layover duration and tier rules.
* **Live Flight Tracking with Fail-Safe Fallback:** Integrates the OpenSky Network REST API for live ADS-B aircraft telemetry with graceful error handling and fallback states when external feeds throttle or time out.

### Tech Stack
* **Backend:** Python, Flask, SQLite
* **Frontend:** HTML5, CSS3, Vanilla JavaScript
* **External API:** OpenSky Network REST API

### Local Setup
1. **Clone the repository:**
   `git clone https://github.com/Nidhii29/WingIt.git`
   `cd WingIt`

2. **Install dependencies and initialize the database:**
   `pip install flask requests`
   `python setup_users.py`

3. **Run the Flask server:**
   `python app.py`
