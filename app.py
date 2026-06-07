from datetime import datetime
import random
import string

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

from models import db, User, Flight, Booking, seed_database


app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///flight_booking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.context_processor
def inject_now():
    return {"now": datetime.now()}


def admin_required():
    return current_user.is_authenticated and current_user.role == "admin"


def generate_reference():
    while True:
        ref = "FB" + "".join(random.choices(string.ascii_uppercase + string.digits, k=7))
        if not Booking.query.filter_by(reference=ref).first():
            return ref


@app.route("/")
def home():
    flights = Flight.query.order_by(Flight.departure_time.asc()).limit(6).all()
    return render_template("home.html", flights=flights)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("admin_dashboard" if user.role == "admin" else "home"))
        flash("Invalid username or password", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        if User.query.filter_by(username=username).first():
            flash("Username already exists", "danger")
            return redirect(url_for("register"))
        user = User(full_name=request.form.get("full_name"), username=username, role="customer")
        user.set_password(request.form.get("password"))
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can login now.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("home"))


@app.route("/flights/search")
def search_flights():
    origin = request.args.get("origin", "").upper().strip()
    destination = request.args.get("destination", "").upper().strip()
    date = request.args.get("date", "").strip()
    query = Flight.query
    if origin:
        query = query.filter(Flight.origin.contains(origin))
    if destination:
        query = query.filter(Flight.destination.contains(destination))
    if date:
        start = datetime.strptime(date, "%Y-%m-%d")
        end = start.replace(hour=23, minute=59, second=59)
        query = query.filter(Flight.departure_time >= start, Flight.departure_time <= end)
    flights = query.order_by(Flight.departure_time.asc()).all()
    return render_template("search_flights.html", flights=flights)


@app.route("/book/<int:flight_id>", methods=["GET", "POST"])
def book_flight(flight_id):
    flight = Flight.query.get_or_404(flight_id)
    if request.method == "POST":
        travel_class = request.form.get("travel_class", "Economy")
        price = flight.business_price if travel_class == "Business" else flight.economy_price
        booking = Booking(
            reference=generate_reference(),
            user_id=current_user.id if current_user.is_authenticated else None,
            flight_id=flight.id,
            passenger_name=request.form.get("passenger_name"),
            passenger_email=request.form.get("passenger_email"),
            passenger_phone=request.form.get("passenger_phone"),
            travel_class=travel_class,
            seat_number=request.form.get("seat_number") or None,
            total_price=price,
        )
        db.session.add(booking)
        db.session.commit()
        return redirect(url_for("ticket", reference=booking.reference))
    return render_template("booking.html", flight=flight)


@app.route("/ticket/<reference>")
def ticket(reference):
    booking = Booking.query.filter_by(reference=reference).first_or_404()
    return render_template("ticket.html", booking=booking)


@app.route("/admin")
@login_required
def admin_dashboard():
    if not admin_required():
        return redirect(url_for("home"))
    stats = {
        "flights": Flight.query.count(),
        "bookings": Booking.query.count(),
        "confirmed": Booking.query.filter_by(status="Confirmed").count(),
        "revenue": sum(b.total_price for b in Booking.query.filter_by(status="Confirmed").all()),
    }
    return render_template("admin/dashboard.html", stats=stats)


@app.route("/admin/flights")
@login_required
def admin_flights():
    if not admin_required():
        return redirect(url_for("home"))
    flights = Flight.query.order_by(Flight.departure_time.asc()).all()
    return render_template("admin/flights.html", flights=flights)


@app.route("/admin/flights/new", methods=["GET", "POST"])
@app.route("/admin/flights/<int:flight_id>/edit", methods=["GET", "POST"])
@login_required
def flight_form(flight_id=None):
    if not admin_required():
        return redirect(url_for("home"))
    flight = Flight.query.get(flight_id) if flight_id else None
    if request.method == "POST":
        if not flight:
            flight = Flight(flight_number=request.form.get("flight_number"))
            db.session.add(flight)
        flight.flight_number = request.form.get("flight_number")
        flight.airline = request.form.get("airline")
        flight.origin = request.form.get("origin").upper()
        flight.destination = request.form.get("destination").upper()
        flight.departure_time = datetime.strptime(request.form.get("departure_time"), "%Y-%m-%dT%H:%M")
        flight.arrival_time = datetime.strptime(request.form.get("arrival_time"), "%Y-%m-%dT%H:%M")
        flight.gate = request.form.get("gate")
        flight.terminal = request.form.get("terminal")
        flight.aircraft = request.form.get("aircraft")
        flight.economy_price = float(request.form.get("economy_price") or 0)
        flight.business_price = float(request.form.get("business_price") or 0)
        flight.total_seats = int(request.form.get("total_seats") or 0)
        flight.status = request.form.get("status")
        db.session.commit()
        flash("Flight saved successfully", "success")
        return redirect(url_for("admin_flights"))
    return render_template("admin/flight_form.html", flight=flight)


@app.route("/admin/flights/<int:flight_id>/delete", methods=["POST"])
@login_required
def delete_flight(flight_id):
    if not admin_required():
        return redirect(url_for("home"))
    db.session.delete(Flight.query.get_or_404(flight_id))
    db.session.commit()
    flash("Flight deleted", "success")
    return redirect(url_for("admin_flights"))


@app.route("/admin/bookings")
@login_required
def admin_bookings():
    if not admin_required():
        return redirect(url_for("home"))
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template("admin/bookings.html", bookings=bookings)


@app.route("/admin/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    if not admin_required():
        return redirect(url_for("home"))
    booking = Booking.query.get_or_404(booking_id)
    booking.status = "Cancelled"
    db.session.commit()
    return redirect(url_for("admin_bookings"))


@app.route("/airport/departures")
def airport_departures():
    flights = Flight.query.order_by(Flight.departure_time.asc()).all()
    return render_template("airport/departures.html", flights=flights)


@app.route("/airport/arrivals")
def airport_arrivals():
    flights = Flight.query.order_by(Flight.arrival_time.asc()).all()
    return render_template("airport/arrivals.html", flights=flights)


@app.route("/api/airport/flights")
def airport_flights_api():
    board = request.args.get("board", "departures")
    flights = Flight.query.order_by(Flight.departure_time.asc() if board == "departures" else Flight.arrival_time.asc()).all()
    return jsonify([
        {
            "flight_number": f.flight_number,
            "airline": f.airline,
            "origin": f.origin,
            "destination": f.destination,
            "departure_time": f.departure_time.strftime("%H:%M"),
            "arrival_time": f.arrival_time.strftime("%H:%M"),
            "gate": f.gate,
            "terminal": f.terminal,
            "status": f.status,
        }
        for f in flights
    ])


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_database()
    app.run(debug=True, host="0.0.0.0", port=5000)
