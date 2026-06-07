-- Flight Booking System Database
CREATE DATABASE flight_booking;

-- Connect to flight_booking before running the remaining statements

CREATE TABLE airlines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10) UNIQUE NOT NULL,
    country VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE airports (
    id SERIAL PRIMARY KEY,
    airport_code VARCHAR(10) UNIQUE NOT NULL,
    airport_name VARCHAR(150) NOT NULL,
    city VARCHAR(100),
    country VARCHAR(100)
);

CREATE TABLE aircraft (
    id SERIAL PRIMARY KEY,
    airline_id INTEGER REFERENCES airlines(id),
    aircraft_code VARCHAR(20),
    aircraft_name VARCHAR(100),
    total_seats INTEGER DEFAULT 180
);

CREATE TABLE flights (
    id SERIAL PRIMARY KEY,
    flight_number VARCHAR(20) UNIQUE NOT NULL,
    airline_id INTEGER REFERENCES airlines(id),
    departure_airport_id INTEGER REFERENCES airports(id),
    arrival_airport_id INTEGER REFERENCES airports(id),
    departure_time TIMESTAMP NOT NULL,
    arrival_time TIMESTAMP NOT NULL,
    gate VARCHAR(20),
    economy_price NUMERIC(10,2),
    business_price NUMERIC(10,2),
    first_class_price NUMERIC(10,2),
    available_seats INTEGER,
    status VARCHAR(30) DEFAULT 'Scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(150),
    role VARCHAR(20) DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE passengers (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    passport_number VARCHAR(50),
    nationality VARCHAR(100),
    birth_date DATE
);

CREATE TABLE bookings (
    id SERIAL PRIMARY KEY,
    booking_reference VARCHAR(20) UNIQUE,
    user_id INTEGER REFERENCES users(id),
    flight_id INTEGER REFERENCES flights(id),
    passenger_id INTEGER REFERENCES passengers(id),
    seat_number VARCHAR(10),
    class_type VARCHAR(20),
    total_price NUMERIC(10,2),
    booking_status VARCHAR(20) DEFAULT 'Confirmed',
    booked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER REFERENCES bookings(id),
    amount NUMERIC(10,2),
    payment_method VARCHAR(50),
    payment_status VARCHAR(20),
    transaction_reference VARCHAR(100),
    paid_at TIMESTAMP
);

INSERT INTO airports (airport_code, airport_name, city, country) VALUES
('BEY','Beirut Rafic Hariri International Airport','Beirut','Lebanon'),
('DXB','Dubai International Airport','Dubai','UAE'),
('DOH','Hamad International Airport','Doha','Qatar'),
('IST','Istanbul Airport','Istanbul','Turkey'),
('LHR','Heathrow Airport','London','United Kingdom');

CREATE VIEW departure_board AS
SELECT
    f.flight_number,
    a.name AS airline,
    ap.airport_code AS destination,
    f.departure_time,
    f.gate,
    f.status
FROM flights f
JOIN airlines a ON f.airline_id = a.id
JOIN airports ap ON f.arrival_airport_id = ap.id;

CREATE VIEW arrival_board AS
SELECT
    f.flight_number,
    a.name AS airline,
    ap.airport_code AS origin,
    f.arrival_time,
    f.gate,
    f.status
FROM flights f
JOIN airlines a ON f.airline_id = a.id
JOIN airports ap ON f.departure_airport_id = ap.id;
