from pathlib import Path

from database import connect, ensure_database


def database_file(name):
    local_path = Path(__file__).resolve().parent.parent / "db" / name
    if local_path.exists():
        return local_path

    container_path = Path("/db") / name
    if container_path.exists():
        return container_path

    raise FileNotFoundError(f"Could not find db/{name}")


def main():
    ensure_database()
    schema = database_file("schema.sql").read_text(encoding="utf-8")
    seed = database_file("seed.sql").read_text(encoding="utf-8")
    with connect() as connection:
        with connection.cursor() as cursor:
            for statement in schema.split(";"):
                if statement.strip():
                    cursor.execute(statement)

            cursor.execute("SELECT COUNT(*) AS total FROM parking_spots")
            if cursor.fetchone()["total"] == 0:
                for statement in seed.split(";"):
                    if statement.strip():
                        cursor.execute(statement)
        connection.commit()
    print("Database ready: 10 VIP spots initialized (8 sample occupied, 2 open).")


if __name__ == "__main__":
    main()
