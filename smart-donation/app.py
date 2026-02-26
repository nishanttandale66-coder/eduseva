from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "smart_donation.db")

app = Flask(__name__)
app.secret_key = "change_this_secret_key"


def get_db():
    conn = sqlite3.connect(DATABASE, timeout=15)
    conn.row_factory = sqlite3.Row
    # Reduce "database is locked" errors for multi-request dev usage
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@app.route("/")
def index():
    return render_template("index.html")


# ---------- AUTH ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (name, email, generate_password_hash(password), role),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.rollback()
            flash("This email is already registered. Please log in instead.")
            return redirect(url_for("login"))
        except sqlite3.OperationalError:
            conn.rollback()
            flash("Database is busy. Please try again in a few seconds.")
            return redirect(url_for("register"))
        finally:
            conn.close()

        flash("Registration successful. Please log in.")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["role"] = user["role"]
            flash("Logged in successfully.")
            return redirect(url_for("index"))
        flash("Invalid credentials")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("index"))


@app.route("/account")
def account():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT name, email, role, created_at FROM users WHERE user_id = ?",
        (session["user_id"],),
    )
    user = cur.fetchone()
    conn.close()

    return render_template("account.html", user=user)


# ---------- STATIC PAGES ----------
@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ---------- DONATIONS ----------
@app.route("/donate", methods=["GET", "POST"])
def donate():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        donation_type = request.form["donation_type"]
        description = request.form["description"]
        quantity = request.form.get("quantity") or None
        unit = request.form.get("unit") or None
        contact_phone = request.form.get("contact_phone")
        pickup_address = request.form["pickup_address"]
        pickup_time = request.form.get("pickup_time")

        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO donations (donor_id, donation_type, description, quantity, unit, contact_phone, pickup_address, pickup_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    donation_type,
                    description,
                    quantity,
                    unit,
                    contact_phone,
                    pickup_address,
                    pickup_time,
                ),
            )
            conn.commit()
        except sqlite3.OperationalError:
            conn.rollback()
            flash("Database is busy. Please try again in a few seconds.")
            return redirect(url_for("donate"))
        finally:
            conn.close()
        flash("Thank you! Your donation has been submitted.")
        return redirect(url_for("donate"))

    return render_template("donate.html")


# ---------- ORGANIZATION REGISTRATION ----------
@app.route("/organizations/register", methods=["GET", "POST"])
def org_register():
    donations = []
    if session.get("role") == "org":
        # Only logged-in organizations can view current donations
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT donation_type,
                   description,
                   quantity,
                   unit,
                   contact_phone,
                   pickup_address,
                   pickup_time,
                   created_at
            FROM donations
            ORDER BY created_at DESC
            """
        )
        donations = cur.fetchall()
        conn.close()

    if request.method == "POST":
        org_name = request.form["org_name"]
        org_type = request.form["org_type"]
        address = request.form["address"]
        contact_person = request.form["contact_person"]
        contact_phone = request.form["contact_phone"]
        email = request.form["email"]
        capacity = request.form.get("capacity") or None

        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO organizations (org_name, org_type, address, contact_person, contact_phone, email, capacity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (org_name, org_type, address, contact_person, contact_phone, email, capacity),
            )
            conn.commit()
        except sqlite3.OperationalError:
            conn.rollback()
            flash("Database is busy. Please try again in a few seconds.")
            return redirect(url_for("org_register"))
        finally:
            conn.close()
        flash("Organization registered successfully.")
        return redirect(url_for("org_register"))

    return render_template("org_register.html", donations=donations)


# ---------- VOLUNTEER REGISTRATION ----------
@app.route("/volunteers/register", methods=["GET", "POST"])
def volunteer_register():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        area = request.form["area"]
        availability = request.form["availability"]

        conn = get_db()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO volunteers (user_id, area, availability)
                VALUES (?, ?, ?)
                """,
                (session["user_id"], area, availability),
            )
            conn.commit()
        except sqlite3.OperationalError:
            conn.rollback()
            flash("Database is busy. Please try again in a few seconds.")
            return redirect(url_for("volunteer_register"))
        finally:
            conn.close()
        flash("Thank you for volunteering!")
        return redirect(url_for("volunteer_register"))

    return render_template("volunteer_register.html")


# ---------- ADMIN DASHBOARD + ANALYTICS ----------
def is_admin():
    return session.get("role") == "admin"


@app.route("/admin")
def admin_dashboard():
    if not is_admin():
        return redirect(url_for("login"))
    return render_template("admin_dashboard.html")


@app.route("/api/analytics/summary")
def analytics_summary():
    if not is_admin():
        return jsonify({"error": "unauthorized"}), 403

    conn = get_db()
    cur = conn.cursor()

    # Total donations
    cur.execute("SELECT COUNT(*) AS total FROM donations")
    total_donations = cur.fetchone()["total"]

    # Average daily donations (NumPy)
    cur.execute("SELECT DATE(created_at) AS d, COUNT(*) AS c FROM donations GROUP BY d")
    rows = cur.fetchall()
    daily_counts = np.array([r["c"] for r in rows]) if rows else np.array([0])
    avg_daily = float(np.mean(daily_counts)) if len(daily_counts) > 0 else 0.0

    # Most donated item category (donation_type)
    cur.execute(
        """
        SELECT donation_type, COUNT(*) AS c
        FROM donations
        GROUP BY donation_type
        ORDER BY c DESC
        LIMIT 1
        """
    )
    top_cat_row = cur.fetchone()
    top_category = top_cat_row["donation_type"] if top_cat_row else None

    # Number of beneficiaries served
    cur.execute("SELECT SUM(count) AS total_beneficiaries FROM beneficiaries")
    ben_row = cur.fetchone()
    total_beneficiaries = ben_row["total_beneficiaries"] or 0

    conn.close()

    return jsonify(
        {
            "total_donations": int(total_donations),
            "average_daily_donations": avg_daily,
            "top_category": top_category,
            "total_beneficiaries": int(total_beneficiaries),
        }
    )


@app.route("/api/analytics/trends")
def analytics_trends():
    if not is_admin():
        return jsonify({"error": "unauthorized"}), 403

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT DATE(created_at) AS date, COUNT(*) AS count FROM donations GROUP BY DATE(created_at) ORDER BY date"
    )
    rows = cur.fetchall()
    conn.close()

    dates = [r["date"] for r in rows]
    counts = [r["count"] for r in rows]

    return jsonify({"dates": dates, "counts": counts})


@app.route("/api/analytics/category_distribution")
def analytics_category_distribution():
    if not is_admin():
        return jsonify({"error": "unauthorized"}), 403

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT donation_type, COUNT(*) AS count FROM donations GROUP BY donation_type"
    )
    rows = cur.fetchall()
    conn.close()

    labels = [r["donation_type"] for r in rows]
    values = [r["count"] for r in rows]

    return jsonify({"labels": labels, "values": values})


if __name__ == "__main__":
    app.run(debug=True)

