import uuid
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from app import app
from database import connect


class SpotStatusRouteTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()
        self.email = f"spot-status-{uuid.uuid4().hex}@domo.com"
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT status, employee_id FROM parking_spots WHERE spot_code = 'VIP-09'"
                )
                self.original_spot = cursor.fetchone()
                cursor.execute(
                    "INSERT INTO employees (full_name, email) VALUES (%s, %s)",
                    ("Spot Status Test Member", self.email),
                )
                self.employee_id = cursor.lastrowid
                cursor.execute(
                    """
                    INSERT INTO waitlist_entries (employee_id, status, joined_at, expires_at)
                    VALUES (%s, 'active', NOW(), DATE_ADD(NOW(), INTERVAL 365 DAY))
                    """,
                    (self.employee_id,),
                )
            connection.commit()

    def tearDown(self):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE parking_spots
                    SET status = %s, employee_id = %s
                    WHERE spot_code = 'VIP-09'
                    """,
                    (
                        self.original_spot["status"],
                        self.original_spot["employee_id"],
                    ),
                )
                cursor.execute(
                    """
                    DELETE FROM payments
                    WHERE waitlist_entry_id IN (
                        SELECT id FROM waitlist_entries WHERE employee_id = %s
                    )
                    """,
                    (self.employee_id,),
                )
                cursor.execute(
                    "UPDATE parking_spots SET status = 'available', employee_id = NULL WHERE employee_id = %s",
                    (self.employee_id,),
                )
                cursor.execute("DELETE FROM vehicles WHERE employee_id = %s", (self.employee_id,))
                cursor.execute(
                    "DELETE FROM waitlist_entries WHERE employee_id = %s",
                    (self.employee_id,),
                )
                cursor.execute("DELETE FROM employees WHERE id = %s", (self.employee_id,))
            connection.commit()

    def award_member(self):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE waitlist_entries SET status = 'awarded' WHERE employee_id = %s",
                    (self.employee_id,),
                )
                cursor.execute(
                    """
                    SELECT id
                    FROM parking_spots
                    WHERE spot_code = 'VIP-09' FOR UPDATE
                    """
                )
                spot = cursor.fetchone()
                cursor.execute(
                    """
                    UPDATE parking_spots
                    SET status = 'occupied', employee_id = %s
                    WHERE id = %s
                    """,
                    (self.employee_id, spot["id"]),
                )
            connection.commit()

    def test_awarded_member_can_check_assigned_spot(self):
        self.award_member()

        response = self.client.post(
            "/waitlist/position",
            data={"email": self.email},
            follow_redirects=True,
        )

        self.assertIn(b"You hold VIP spot VIP-09", response.data)
        self.assertIn(b"VIP-09", response.data)

    def test_awarded_member_gets_spot_holder_renewal_message(self):
        self.award_member()

        response = self.client.post(
            "/waitlist/renew",
            data={"email": self.email, "confirm_fee": "yes"},
            follow_redirects=True,
        )

        self.assertIn(
            b"You already hold a VIP spot and do not need to renew.",
            response.data,
        )

    def test_active_waitlist_member_can_still_renew(self):
        response = self.client.post(
            "/waitlist/renew",
            data={"email": self.email, "confirm_fee": "yes"},
            follow_redirects=True,
        )

        self.assertIn(b"Your demo renewal is recorded for another year.", response.data)

    def test_unknown_email_does_not_show_spot_status(self):
        response = self.client.post(
            "/waitlist/position",
            data={"email": f"missing-{uuid.uuid4().hex}@domo.com"},
            follow_redirects=True,
        )

        self.assertIn(b"No active waitlist entry or awarded spot", response.data)


if __name__ == "__main__":
    unittest.main()
