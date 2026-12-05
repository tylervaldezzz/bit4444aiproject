import uuid
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from app import app
from database import connect


class VehicleRouteTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()
        self.employee_ids = []
        self.email = f"vehicle-test-{uuid.uuid4().hex}@domo.com"
        self.employee_id = self.create_member(self.email)

    def tearDown(self):
        with connect() as connection:
            with connection.cursor() as cursor:
                for employee_id in self.employee_ids:
                    cursor.execute("DELETE FROM vehicles WHERE employee_id = %s", (employee_id,))
                    cursor.execute(
                        "DELETE FROM waitlist_entries WHERE employee_id = %s",
                        (employee_id,),
                    )
                    cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
            connection.commit()

    def create_member(self, email):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO employees (full_name, email) VALUES (%s, %s)",
                    ("Vehicle Test Member", email),
                )
                employee_id = cursor.lastrowid
                cursor.execute(
                    """
                    INSERT INTO waitlist_entries (employee_id, status, joined_at, expires_at)
                    VALUES (%s, 'active', NOW(), DATE_ADD(NOW(), INTERVAL 365 DAY))
                    """,
                    (employee_id,),
                )
            connection.commit()
        self.employee_ids.append(employee_id)
        return employee_id

    def post_vehicle(self, plate, **overrides):
        data = {
            "email": self.email,
            "year": "2024",
            "make": "Domo",
            "model": "Comet",
            "plate": plate,
        }
        data.update(overrides)
        return self.client.post("/vehicles/add", data=data, follow_redirects=True)

    def get_vehicles(self, employee_id=None):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, model_year, make, model, plate
                    FROM vehicles
                    WHERE employee_id = %s
                    ORDER BY id
                    """,
                    (employee_id or self.employee_id,),
                )
                return cursor.fetchall()

    def test_member_can_add_update_and_remove_a_vehicle(self):
        add_response = self.post_vehicle(" ab123 ")
        self.assertIn(b"Vehicle added to your reservation.", add_response.data)
        vehicle = self.get_vehicles()[0]
        self.assertEqual(vehicle["plate"], "AB123")

        update_response = self.client.post(
            f"/vehicles/{vehicle['id']}/update",
            data={
                "email": self.email,
                "year": "2025",
                "make": "DOMO",
                "model": "Comet S",
                "plate": "NEW123",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Vehicle details updated.", update_response.data)
        updated_vehicle = self.get_vehicles()[0]
        self.assertEqual(
            (
                updated_vehicle["model_year"],
                updated_vehicle["make"],
                updated_vehicle["model"],
                updated_vehicle["plate"],
            ),
            (2025, "DOMO", "Comet S", "NEW123"),
        )

        delete_response = self.client.post(
            f"/vehicles/{vehicle['id']}/delete",
            data={"email": self.email},
            follow_redirects=True,
        )
        self.assertIn(b"Vehicle removed from your reservation.", delete_response.data)
        self.assertEqual(self.get_vehicles(), ())

    def test_member_cannot_add_more_than_two_vehicles(self):
        self.post_vehicle("CAR001")
        self.post_vehicle("CAR002")
        response = self.post_vehicle("CAR003")

        self.assertIn(b"A reservation can have no more than two vehicles.", response.data)
        self.assertEqual(len(self.get_vehicles()), 2)

    def test_plate_length_accepts_both_limits(self):
        self.post_vehicle("A")
        self.post_vehicle("ABC1234")

        self.assertEqual(
            [vehicle["plate"] for vehicle in self.get_vehicles()],
            ["A", "ABC1234"],
        )

    def test_vehicle_fields_are_validated(self):
        invalid_details = [
            {"year": "85"},
            {"year": "1885"},
            {"make": " "},
            {"model": " "},
            {"plate": ""},
            {"plate": "TOOLONG8"},
        ]
        for index, overrides in enumerate(invalid_details):
            with self.subTest(overrides=overrides):
                data = {
                    "email": self.email,
                    "year": "2024",
                    "make": "Domo",
                    "model": "Comet",
                    "plate": f"VALID{index}",
                }
                data.update(overrides)
                response = self.client.post(
                    "/vehicles/add",
                    data=data,
                    follow_redirects=True,
                )
                self.assertIn(b"Enter ", response.data)
                self.assertEqual(self.get_vehicles(), ())

    def test_duplicate_plates_are_rejected_on_add_and_update(self):
        other_email = f"vehicle-test-{uuid.uuid4().hex}@domo.com"
        other_employee_id = self.create_member(other_email)
        self.client.post(
            "/vehicles/add",
            data={
                "email": other_email,
                "year": "2023",
                "make": "Domo",
                "model": "Other",
                "plate": "DUP123",
            },
        )

        duplicate_add = self.post_vehicle("dup123")
        self.assertIn(b"That license plate is already registered.", duplicate_add.data)
        self.assertEqual(self.get_vehicles(), ())

        own_add = self.post_vehicle("OWN123")
        self.assertIn(b"Vehicle added to your reservation.", own_add.data)
        own_vehicle = self.get_vehicles()[0]
        duplicate_update = self.client.post(
            f"/vehicles/{own_vehicle['id']}/update",
            data={
                "email": self.email,
                "year": "2024",
                "make": "Domo",
                "model": "Comet",
                "plate": "DUP123",
            },
            follow_redirects=True,
        )
        self.assertIn(b"That license plate is already registered.", duplicate_update.data)
        self.assertEqual(self.get_vehicles()[0]["plate"], "OWN123")
        self.assertEqual(len(self.get_vehicles(other_employee_id)), 1)

    def test_vehicle_lookup_only_displays_a_current_member_reservation(self):
        response = self.client.post(
            "/vehicles/lookup",
            data={"email": self.email},
            follow_redirects=True,
        )
        self.assertIn(self.email.encode(), response.data)
        self.assertIn(b"No vehicles are registered yet.", response.data)
        self.assertIn(b"Add a vehicle", response.data)

    def test_member_can_cancel_reservation_and_all_profile_data_is_removed(self):
        self.post_vehicle("CANCEL1")

        response = self.client.post(
            "/waitlist/cancel",
            data={"email": self.email},
            follow_redirects=True,
        )

        self.assertIn(
            b"Your reservation and profile data were deleted. Enroll again from scratch if you return.",
            response.data,
        )
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM employees WHERE email = %s",
                    (self.email,),
                )
                self.assertIsNone(cursor.fetchone())
                cursor.execute(
                    "SELECT id FROM waitlist_entries WHERE employee_id = %s",
                    (self.employee_id,),
                )
                self.assertIsNone(cursor.fetchone())
                cursor.execute(
                    "SELECT id FROM vehicles WHERE employee_id = %s",
                    (self.employee_id,),
                )
                self.assertIsNone(cursor.fetchone())

    def test_canceled_member_is_not_found_for_vehicle_management_or_redrawn(self):
        self.post_vehicle("CANCEL2")
        self.client.post(
            "/waitlist/cancel",
            data={"email": self.email},
            follow_redirects=True,
        )

        lookup_response = self.client.post(
            "/vehicles/lookup",
            data={"email": self.email},
            follow_redirects=True,
        )
        self.assertIn(
            b"No active reservation or awarded pass was found",
            lookup_response.data,
        )

        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id
                    FROM waitlist_entries
                    WHERE status = 'active' AND expires_at > NOW() AND employee_id = %s
                    """,
                    (self.employee_id,),
                )
                self.assertIsNone(cursor.fetchone())

    def test_canceling_an_awarded_member_reopens_their_spot(self):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE waitlist_entries SET status = 'awarded' WHERE employee_id = %s",
                    (self.employee_id,),
                )
                cursor.execute(
                    """
                    UPDATE parking_spots
                    SET status = 'occupied', employee_id = %s
                    WHERE spot_code = 'VIP-09'
                    """,
                    (self.employee_id,),
                )
            connection.commit()

        response = self.client.post(
            "/waitlist/cancel",
            data={"email": self.email},
            follow_redirects=True,
        )

        self.assertIn(
            b"Your reservation and profile data were deleted.",
            response.data,
        )
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT status, employee_id FROM parking_spots WHERE spot_code = 'VIP-09'"
                )
                spot = cursor.fetchone()
                self.assertEqual(spot["status"], "available")
                self.assertIsNone(spot["employee_id"])

    def test_expired_member_can_still_cancel_profile_data(self):
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE waitlist_entries SET expires_at = DATE_SUB(NOW(), INTERVAL 1 DAY) WHERE employee_id = %s",
                    (self.employee_id,),
                )
            connection.commit()
        self.post_vehicle("EXPIRED")

        response = self.client.post(
            "/waitlist/cancel",
            data={"email": self.email},
            follow_redirects=True,
        )

        self.assertIn(
            b"Your reservation and profile data were deleted.",
            response.data,
        )
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM employees WHERE id = %s",
                    (self.employee_id,),
                )
                self.assertIsNone(cursor.fetchone())


if __name__ == "__main__":
    unittest.main()
