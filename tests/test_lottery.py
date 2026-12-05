import unittest
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from app import app
from services import draw_one


class LotteryTests(unittest.TestCase):
    def test_draw_assigns_an_open_spot_to_an_eligible_member(self):
        class Cursor:
            def __init__(self):
                self.results = [
                    {"id": 4, "spot_code": "VIP-04"},
                    {"id": 17, "employee_id": 9},
                ]
                self.statements = []

            def execute(self, statement, params=None):
                self.statements.append((statement, params))

            def fetchone(self):
                return self.results.pop(0)

        cursor = Cursor()
        result = draw_one(cursor)

        self.assertEqual(
            result,
            {"spot_code": "VIP-04", "waitlist_entry_id": 17},
        )
        self.assertEqual(len(cursor.statements), 4)
        self.assertEqual(cursor.statements[2][1], (9, 4))
        self.assertEqual(cursor.statements[3][1], (17,))

    def test_draw_does_nothing_when_there_is_no_open_spot(self):
        class Cursor:
            def execute(self, statement, params=None):
                pass

            def fetchone(self):
                return None

        self.assertIsNone(draw_one(Cursor()))

    def test_open_spot_stays_available_when_waitlist_is_empty(self):
        class Cursor:
            def __init__(self):
                self.results = [
                    {"id": 4, "spot_code": "VIP-04"},
                    None,
                ]
                self.statements = []

            def execute(self, statement, params=None):
                self.statements.append((statement, params))

            def fetchone(self):
                return self.results.pop(0)

        cursor = Cursor()
        self.assertIsNone(draw_one(cursor))
        self.assertEqual(len(cursor.statements), 2)


class VacancyRouteTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_public_vacancy_action_works_without_a_staff_key(self):
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        cursor.fetchone.return_value = {"id": 4, "employee_id": None}

        with patch.dict(os.environ, {}, clear=True):
            with patch("app.connect") as connect_mock:
                connect_mock.return_value.__enter__.return_value = connection
                with patch("app.draw_one", return_value=None):
                    response = self.client.post(
                        "/staff/vacate",
                        data={"spot_code": "VIP-04"},
                    )

        self.assertEqual(response.status_code, 302)
        connection.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
