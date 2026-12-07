-- 1. CLEAN SLATE
DROP TABLE IF EXISTS Payments;
DROP TABLE IF EXISTS Layovers;
DROP TABLE IF EXISTS Crew;
DROP TABLE IF EXISTS Hotels;
DROP TABLE IF EXISTS Airlines;

-- 2. CREATE MASTER TABLES
CREATE TABLE Airlines (
    airline_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    airline_name TEXT NOT NULL, 
    country_code TEXT, 
    contact_email TEXT
);

CREATE TABLE Hotels (
    HotelID INTEGER PRIMARY KEY AUTOINCREMENT, 
    HotelName TEXT NOT NULL, 
    City TEXT NOT NULL, 
    DailyRate REAL NOT NULL
);

-- 3. CREATE LINKED TABLES
CREATE TABLE Crew (
    CrewID INTEGER PRIMARY KEY AUTOINCREMENT, 
    Name TEXT NOT NULL, 
    Role TEXT CHECK (Role IN ('Captain', 'First Officer', 'Cabin Crew')) NOT NULL, 
    BaseCity TEXT NOT NULL, 
    airline_id INTEGER, 
    FOREIGN KEY (airline_id) REFERENCES Airlines(airline_id)
);

CREATE TABLE Layovers (
    LayoverID INTEGER PRIMARY KEY AUTOINCREMENT, 
    CrewID INTEGER, 
    HotelID INTEGER, 
    CheckInDate DATE NOT NULL, 
    CheckOutDate DATE NOT NULL, 
    TotalAllowance REAL, 
    FOREIGN KEY (CrewID) REFERENCES Crew(CrewID), 
    FOREIGN KEY (HotelID) REFERENCES Hotels(HotelID)
);

CREATE TABLE Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    layover_id INTEGER, 
    amount_paid REAL, 
    payment_status TEXT CHECK(payment_status IN ('Pending', 'Processed', 'Failed')) DEFAULT 'Pending', 
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    FOREIGN KEY (layover_id) REFERENCES Layovers(layover_id)
);

-- 4. TEST DATA INSERTION
INSERT INTO Airlines (airline_name, country_code, contact_email) VALUES ('Air India', 'IN', 'ops@airindia.in');
INSERT INTO Airlines (airline_name, country_code, contact_email) VALUES ('Emirates', 'UAE', 'crew.support@emirates.com');

INSERT INTO Crew (Name, Role, BaseCity, airline_id) VALUES ('Yuvi', 'Captain', 'Bengaluru', 2);
INSERT INTO Crew (Name, Role, BaseCity, airline_id) VALUES ('Juice', 'First Officer', 'Mumbai', 1);

INSERT INTO Hotels (HotelName, City, DailyRate) VALUES ('The Sky Inn', 'Dubai', 150.0);
INSERT INTO Hotels (HotelName, City, DailyRate) VALUES ('Cloud Nine Resorts', 'Singapore', 200.0);

-- Step D: Adding TotalAllowance calculation manually for the first test entry
INSERT INTO Layovers (CrewID, HotelID, CheckInDate, CheckOutDate, TotalAllowance) 
VALUES (1, 1, '2026-03-01', '2026-03-06', 750.0);

-- Step E: Link the payment
INSERT INTO Payments (layover_id, amount_paid, payment_status) VALUES (1, 750.0, 'Pending');

UPDATE Hotels SET DailyRate = 12500 WHERE HotelID = 1;
UPDATE Hotels SET DailyRate = 18000 WHERE HotelID = 2;