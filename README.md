# Flight Booking System

A full Flask flight booking system with customer booking, admin flight management, bookings, printable tickets, and airport departure/arrival display screens.

## Features

- Customer flight search
- Passenger booking form
- Printable ticket page
- Admin login
- Add, edit, delete flights
- Manage flight gate, terminal, status, prices, seats
- View and cancel bookings
- Airport departures board
- Airport arrivals board
- Auto-refreshing airport screens every 5 seconds

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login
- SQLite by default
- HTML / CSS / JavaScript

## Default Admin

```txt
username: admin
password: admin123
```

## Run Project

```bash
pip install -r requirements.txt
python app.py
```

Open:

```txt
http://127.0.0.1:5000
```

## Important Pages

```txt
/                      Customer home
/flights/search        Search flights
/book/<flight_id>      Book a flight
/ticket/<reference>    Ticket page
/login                 Login
/admin                 Admin dashboard
/admin/flights         Manage flights
/admin/bookings        Manage bookings
/airport/departures    Departure airport screen
/airport/arrivals      Arrival airport screen
```

## Notes

The database is created automatically on first run inside the `instance` folder. Sample flights are inserted automatically.
