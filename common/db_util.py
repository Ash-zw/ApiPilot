from typing import Any

import pymysql


class DBUtil:
    def __init__(self, host: str, user: str, password: str, database: str, port: int = 3306) -> None:
        self.connection = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            port=port,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        )

    def query_one(self, sql: str, args: tuple[Any, ...] | None = None) -> dict[str, Any] | None:
        with self.connection.cursor() as cursor:
            cursor.execute(sql, args)
            return cursor.fetchone()

    def query_all(self, sql: str, args: tuple[Any, ...] | None = None) -> list[dict[str, Any]]:
        with self.connection.cursor() as cursor:
            cursor.execute(sql, args)
            return list(cursor.fetchall())

    def execute(self, sql: str, args: tuple[Any, ...] | None = None) -> int:
        with self.connection.cursor() as cursor:
            affected_rows = cursor.execute(sql, args)
        self.connection.commit()
        return affected_rows

    def close(self) -> None:
        self.connection.close()

