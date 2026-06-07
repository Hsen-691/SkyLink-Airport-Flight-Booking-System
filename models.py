from datetime import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash


db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="customer")  # admin/customer
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Airport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(8), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    country = db.Column(db.String(80), nullable=False)


class Flight(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(20), unique=True, nullable=False)
    airline = db.Column(db.String(120), nullable=False)
    origin = db.Column(db.String(80), nullable=False)
    destination = db.Column(db.String(80), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    estimated_departure = db.Column(db.DateTime, nullable=True)
    estimated_arrival = db.Column(db.DateTime, nullable=True)
    gate = db.Column(db.String(20), default="TBA")
    terminal = db.Column(db.String(20), default="TBA")
    aircraft = db.Column(db.String(80), default="Airbus A320")
    economy_price = db.Column(db.Float, default=100.0)
    business_price = db.Column(db.Float, default=250.0)
    total_seats = db.Column(db.Integer, default=120)
    status = db.Column(db.String(30), default="Scheduled")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship("Booking", backref="flight", lazy=True, cascade="all, delete-orphan")

    @property
    def booked_seats_count(self):
        return sum(1 for b in self.bookings if b.status == "Confirmed")

    @property
    def available_seats(self):
        return max(self.total_seats - self.booked_seats_count, 0)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    flight_id = db.Column(db.Integer, db.ForeignKey("flight.id"), nullable=False)
    passenger_name = db.Column(db.String(120), nullable=False)
    passenger_email = db.Column(db.String(120), nullable=False)
    passenger_phone = db.Column(db.String(40), nullable=False)
    travel_class = db.Column(db.String(20), default="Economy")
    seat_number = db.Column(db.String(10), nullable=True)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default="Confirmed")
    payment_status = db.Column(db.String(30), default="Paid")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def seed_database():
    if not User.query.filter_by(username="admin").first():
        admin = User(full_name="System Admin", username="admin", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

    if Airport.query.count() == 0:
        airports = [
            Airport(code="BEY", name="Beirut-Rafic Hariri International Airport", city="Beirut", country="Lebanon"),
            Airport(code="DXB", name="Dubai International Airport", city="Dubai", country="UAE"),
            Airport(code="IST", name="Istanbul Airport", city="Istanbul", country="Turkey"),
            Airport(code="CDG", name="Charles de Gaulle Airport", city="Paris", country="France"),
            Airport(code="LHR", name="Heathrow Airport", city="London", country="United Kingdom"),
        ]
        db.session.add_all(airports)

    if Flight.query.count() == 0:
        flights = [
            Flight(flight_number="MEA201", airline="Middle East Airlines", origin="BEY", destination="DXB", departure_time=datetime(2026, 6, 8, 8, 30), arrival_time=datetime(2026, 6, 8, 12, 15), gate="A3", terminal="1", status="Boarding", economy_price=220, business_price=520),
            Flight(flight_number="TK829", airline="Turkish Airlines", origin="BEY", destination="IST", departure_time=datetime(2026, 6, 8, 10, 10), arrival_time=datetime(2026, 6, 8, 12, 5), gate="B1", terminal="1", status="Scheduled", economy_price=180, business_price=430),
            Flight(flight_number="AF565", airline="Air France", origin="BEY", destination="CDG", departure_time=datetime(2026, 6, 8, 14, 45), arrival_time=datetime(2026, 6, 8, 18, 35), gate="C2", terminal="2", status="Delayed", economy_price=330, business_price=790),
            Flight(flight_number="BA149", airline="British Airways", origin="LHR", destination="BEY", departure_time=datetime(2026, 6, 8, 9, 40), arrival_time=datetime(2026, 6, 8, 16, 10), gate="D4", terminal="2", status="Scheduled", economy_price=310, business_price=760),
        ]
        db.session.add_all(flights)

    db.session.commit()
