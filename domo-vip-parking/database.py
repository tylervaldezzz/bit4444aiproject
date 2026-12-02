import os
import re
from contextlib import contextmanager

import pymysql


def get_connection_settings(include_database=True):
    settings = {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
    }
    if include_database:
        settings["database"] = os.getenv("DB_NAME", "domo_vip_parking")
    return settings


@contextmanager
def connect(include_database=True):
    connection = pymysql.connect(**get_connection_settings(include_database))
    try:
        yield connection
    finally:
        connection.close()


def ensure_database():
    database_name = os.getenv("DB_NAME", "domo_vip_parking")
    if not re.fullmatch(r"[A-Za-z0-9_]+", database_name):
        raise ValueError("DB_NAME may contain only letters, numbers, and underscores.")
    with connect(include_database=False) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        connection.commit()
