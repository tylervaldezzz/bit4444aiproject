from pathlib import Path

from database import connect, ensure_database


SPOT_LOCATIONS = [
    "North garage · Level 1",
    "North garage · Level 1",
    "Main entrance · Covered",
    "Main entrance · Covered",
    "East garage · Level 1",
    "East garage · Level 1",
    "Executive row · Covered",
    "Executive row · Covered",
    "Visitor wing · Level 1",
    "Visitor wing · Level 1",
]


def main():
    ensure_database()
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connect() as connection:
        with connection.cursor() as cursor:
            for statement in schema.split(";"):
                if statement.strip():
                    cursor.execute(statement)

            cursor.execute("SELECT COUNT(*) AS total FROM parking_spots")
            if cursor.fetchone()["total"] == 0:
                for index, location in enumerate(SPOT_LOCATIONS, start=1):
                    occupied = index <= 8
                    employee_id = None
                    if occupied:
                        cursor.execute(
                            """
                            INSERT INTO employees (full_name, email)
                            VALUES (%s, %s)
                            """,
                            (
                                f"Sample current holder {index:02d}",
                                f"current-holder-{index:02d}@demo.invalid",
                            ),
                        )
                        employee_id = cursor.lastrowid
                    cursor.execute(
                        """
                        INSERT INTO parking_spots
                            (spot_code, display_name, location_description, status, employee_id)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            f"VIP-{index:02d}",
                            f"VIP {index:02d}",
                            location,
                            "occupied" if occupied else "available",
                            employee_id,
                        ),
                    )
        connection.commit()
    print("Database ready: 10 VIP spots initialized (8 sample occupied, 2 open).")


if __name__ == "__main__":
    main()
