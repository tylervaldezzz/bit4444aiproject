import os

import pymysql
from flask import Flask, flash, redirect, render_template, request, url_for

from database import connect
from services import draw_one


ANNUAL_FEE_CENTS = 10000
EMAIL_DOMAIN = os.getenv("DOMO_EMAIL_DOMAIN", "domo.com").lower().lstrip("@")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or os.urandom(32)


def fee_label():
    return "${:,.2f}".format(ANNUAL_FEE_CENTS / 100)


def is_employee_email(email):
    parts = email.split("@")
    return len(parts) == 2 and bool(parts[0]) and parts[1] == EMAIL_DOMAIN


def get_dashboard_data():
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, spot_code, display_name, location_description, status
                FROM parking_spots
                ORDER BY id
                """
            )
            spots = cursor.fetchall()
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM waitlist_entries
                WHERE status = 'active' AND expires_at > NOW()
                """
            )
            waitlist_count = cursor.fetchone()["total"]
    occupied_count = sum(1 for spot in spots if spot["status"] == "occupied")
    return {
        "spots": spots,
        "occupied_count": occupied_count,
        "available_count": len(spots) - occupied_count,
        "waitlist_count": waitlist_count,
        "capacity": len(spots),
    }


@app.route("/")
def index():
    data = get_dashboard_data()
    data["annual_fee"] = fee_label()
    return render_template("index.html", **data)


@app.post("/waitlist/join")
def join_waitlist():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    confirmed = request.form.get("confirm_fee") == "yes"

    if not full_name or len(full_name) > 120:
        flash("Enter your name (up to 120 characters).", "error")
        return redirect(url_for("index") + "#join")
    if len(email) > 254 or not is_employee_email(email):
        flash("Use your DOMO work email address to join.", "error")
        return redirect(url_for("index") + "#join")
    if not confirmed:
        flash("Confirm the annual fee to continue.", "error")
        return redirect(url_for("index") + "#join")

    try:
        with connect() as connection:
            with connection.cursor() as cursor:
                connection.begin()
                cursor.execute(
                    "SELECT id, full_name FROM employees WHERE email = %s FOR UPDATE",
                    (email,),
                )
                employee = cursor.fetchone()
                if employee is None:
                    cursor.execute(
                        "INSERT INTO employees (full_name, email) VALUES (%s, %s)",
                        (full_name, email),
                    )
                    employee_id = cursor.lastrowid
                else:
                    employee_id = employee["id"]
                    cursor.execute(
                        "UPDATE employees SET full_name = %s WHERE id = %s",
                        (full_name, employee_id),
                    )

                cursor.execute(
                    """
                    SELECT id FROM waitlist_entries
                    WHERE employee_id = %s AND status IN ('active', 'awarded')
                    LIMIT 1 FOR UPDATE
                    """,
                    (employee_id,),
                )
                if cursor.fetchone():
                    connection.rollback()
                    flash("You already have an active waitlist entry or a VIP pass.", "info")
                    return redirect(url_for("index") + "#join")

                cursor.execute(
                    """
                    INSERT INTO waitlist_entries (employee_id, status, joined_at, expires_at)
                    VALUES (%s, 'active', NOW(), DATE_ADD(NOW(), INTERVAL 365 DAY))
                    """,
                    (employee_id,),
                )
                entry_id = cursor.lastrowid
                cursor.execute(
                    """
                    INSERT INTO payments
                        (waitlist_entry_id, amount_cents, payment_type, period_start, period_end)
                    VALUES (%s, %s, 'annual_fee', NOW(), DATE_ADD(NOW(), INTERVAL 365 DAY))
                    """,
                    (entry_id, ANNUAL_FEE_CENTS),
                )
                assigned = draw_one(cursor)
                connection.commit()
        if assigned:
            flash(
                "Your demo payment is recorded. The lottery selected you for "
                f"{assigned['spot_code']}.",
                "success",
            )
        else:
            flash(
                "Your demo payment is recorded and you are on the waitlist. "
                "A fair lottery runs when a VIP spot opens.",
                "success",
            )
    except pymysql.MySQLError:
        app.logger.exception("Unable to process waitlist enrollment")
        raise
    return redirect(url_for("index") + "#join")


@app.post("/waitlist/renew")
def renew_waitlist():
    email = request.form.get("email", "").strip().lower()
    confirmed = request.form.get("confirm_fee") == "yes"
    if len(email) > 254 or not is_employee_email(email):
        flash("Use your DOMO work email address.", "error")
        return redirect(url_for("index") + "#renew")
    if not confirmed:
        flash("Confirm the annual fee to continue.", "error")
        return redirect(url_for("index") + "#renew")

    try:
        with connect() as connection:
            with connection.cursor() as cursor:
                connection.begin()
                cursor.execute(
                    """
                    SELECT w.id, w.status, w.expires_at
                    FROM waitlist_entries AS w
                    JOIN employees AS e ON e.id = w.employee_id
                    WHERE e.email = %s AND w.status = 'active'
                    ORDER BY w.id DESC
                    LIMIT 1 FOR UPDATE
                    """,
                    (email,),
                )
                entry = cursor.fetchone()
                if entry is None:
                    connection.rollback()
                    flash("No renewable waitlist entry was found for that email.", "error")
                    return redirect(url_for("index") + "#renew")

                cursor.execute(
                    """
                    UPDATE waitlist_entries
                    SET status = 'active',
                        expires_at = DATE_ADD(
                            GREATEST(expires_at, NOW()), INTERVAL 365 DAY
                        )
                    WHERE id = %s
                    """,
                    (entry["id"],),
                )
                cursor.execute(
                    """
                    INSERT INTO payments
                        (waitlist_entry_id, amount_cents, payment_type, period_start, period_end)
                    SELECT id, %s, 'annual_fee',
                        DATE_SUB(expires_at, INTERVAL 365 DAY), expires_at
                    FROM waitlist_entries WHERE id = %s
                    """,
                    (ANNUAL_FEE_CENTS, entry["id"]),
                )
                connection.commit()
        flash("Your demo renewal is recorded for another year.", "success")
    except pymysql.MySQLError:
        app.logger.exception("Unable to renew waitlist entry")
        raise
    return redirect(url_for("index") + "#renew")


@app.post("/waitlist/position")
def waitlist_position():
    email = request.form.get("email", "").strip().lower()
    if len(email) > 254 or not is_employee_email(email):
        flash("Use your DOMO work email address.", "error")
        return redirect(url_for("index") + "#position")

    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT w.id, w.joined_at
                FROM waitlist_entries AS w
                JOIN employees AS e ON e.id = w.employee_id
                WHERE e.email = %s AND w.status = 'active' AND w.expires_at > NOW()
                ORDER BY w.id DESC
                LIMIT 1
                """,
                (email,),
            )
            entry = cursor.fetchone()
            if entry is None:
                flash("No active waitlist entry was found for that email.", "error")
                return redirect(url_for("index") + "#position")
            cursor.execute(
                """
                SELECT COUNT(*) AS position
                FROM waitlist_entries
                WHERE status = 'active' AND expires_at > NOW()
                    AND (joined_at < %s OR (joined_at = %s AND id <= %s))
                """,
                (entry["joined_at"], entry["joined_at"], entry["id"]),
            )
            position = cursor.fetchone()["position"]
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM waitlist_entries
                WHERE status = 'active' AND expires_at > NOW()
                """
            )
            total = cursor.fetchone()["total"]
    flash(
        f"Your reference position is {position} of {total}. "
        "Spots are awarded by random draw, not by position.",
        "info",
    )
    return redirect(url_for("index") + "#position")


@app.post("/staff/vacate")
def vacate_spot():
    configured_key = os.getenv("DOMO_STAFF_KEY")
    supplied_key = request.form.get("staff_key", "")
    spot_code = request.form.get("spot_code", "").strip()
    if not configured_key or supplied_key != configured_key:
        flash("Staff authorization failed. Configure DOMO_STAFF_KEY for this demo action.", "error")
        return redirect(url_for("index") + "#spots")

    try:
        with connect() as connection:
            with connection.cursor() as cursor:
                connection.begin()
                cursor.execute(
                    """
                    SELECT id, employee_id
                    FROM parking_spots
                    WHERE spot_code = %s AND status = 'occupied'
                    LIMIT 1 FOR UPDATE
                    """,
                    (spot_code,),
                )
                spot = cursor.fetchone()
                if spot is None:
                    connection.rollback()
                    flash("That spot is not currently occupied.", "error")
                    return redirect(url_for("index") + "#spots")

                if spot["employee_id"] is not None:
                    cursor.execute(
                        """
                        UPDATE waitlist_entries
                        SET status = 'withdrawn'
                        WHERE employee_id = %s AND status = 'awarded'
                        """,
                        (spot["employee_id"],),
                    )
                cursor.execute(
                    """
                    UPDATE parking_spots
                    SET status = 'available', employee_id = NULL
                    WHERE id = %s
                    """,
                    (spot["id"],),
                )
                assigned = draw_one(cursor)
                connection.commit()
        if assigned:
            flash(
                f"{spot_code} opened and the lottery awarded it to a waitlisted employee.",
                "success",
            )
        else:
            flash(f"{spot_code} is now available; no eligible waitlist members were found.", "info")
    except pymysql.MySQLError:
        app.logger.exception("Unable to release VIP parking spot")
        raise
    return redirect(url_for("index") + "#spots")


@app.errorhandler(pymysql.MySQLError)
def handle_database_error(error):
    app.logger.exception("Database request failed: %s", error)
    return (
        render_template(
            "error.html",
            message=(
                "The MySQL database is unavailable. Check your DB_* settings and run "
                "python init_db.py before starting the application."
            ),
        ),
        503,
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
