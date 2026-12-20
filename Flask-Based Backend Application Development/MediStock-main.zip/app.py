import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from auth import register_user, authenticate_user
from inventory import view_medicines, add_medicine as db_add_medicine
from notifications import send_low_stock_alert

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "medistock-dev-secret-key")


def get_dashboard_data():
    medicines = view_medicines()
    today = datetime.today().date()

    available_stock = 0
    low_stock = 0
    expired_medicines = 0

    for med in medicines:
        qty = int(med.get("quantity", 0))
        min_stock = int(med.get("min_stock", 0))
        med["minimum_stock"] = min_stock

        if qty > 0:
            available_stock += 1
        if qty <= min_stock:
            low_stock += 1

        expiry_str = str(med.get("expiry_date", "")).strip()
        if expiry_str:
            try:
                expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d").date()
                if expiry_date < today:
                    expired_medicines += 1
            except ValueError:
                pass

    return {
        "medicines": medicines,
        "total_medicines": len(medicines),
        "available_stock": available_stock,
        "low_stock": low_stock,
        "expired_medicines": expired_medicines,
    }


@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        success, message = register_user(name, email, password)
        if success:
            flash(message, "success")
            return redirect(url_for("login"))
        flash(message, "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = authenticate_user(email, password)
        if user:
            session["user"] = user
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    data = get_dashboard_data()
    return render_template("dashboard.html", user=session["user"], **data)


@app.route("/inventory")
def inventory():
    if "user" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("dashboard"))


@app.route("/add-medicine", methods=["GET", "POST"])
def add_medicine():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        medicine_id = str(uuid.uuid4())
        medicine_name = request.form.get("medicine_name", "").strip()
        batch_number = request.form.get("batch_number", "").strip()
        quantity = int(request.form.get("quantity", 0))
        expiry_date = request.form.get("expiry_date", "").strip()
        min_stock = int(request.form.get("minimum_stock", 0))

        db_add_medicine(
            medicine_id, medicine_name, quantity, batch_number, expiry_date, min_stock
        )

        if quantity <= min_stock:
            try:
                send_low_stock_alert(medicine_name, quantity, min_stock)
            except Exception as error:
                print("Alert failed:", error)

        return redirect(url_for("dashboard"))

    return render_template("add_medicine.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)