"""Small SQLite/PostgreSQL connection adapter for JanSahayak.

Local development keeps using SQLite. When DATABASE_URL is present (Vercel),
the same call sites use Neon PostgreSQL.
"""
import os
import re
import sqlite3


class HybridRow(dict):
    """Mapping row that also supports SQLite-style numeric indexing."""
    def __init__(self, pairs):
        super().__init__(pairs)
        self._columns = tuple(self.keys())

    def __getitem__(self, key):
        if isinstance(key, int):
            key = self._columns[key]
        return super().__getitem__(key)


def _postgres_row_factory(cursor):
    columns = tuple(column.name for column in cursor.description)
    return lambda values: HybridRow(zip(columns, values))


class PostgresConnection:
    def __init__(self, dsn, timeout=5):
        import psycopg
        self._connection = psycopg.connect(
            dsn,
            connect_timeout=max(1, int(timeout)),
            row_factory=_postgres_row_factory,
        )

    @staticmethod
    def _sql(query):
        query = query.replace("?", "%s")
        ignored = bool(re.match(r"\s*INSERT\s+OR\s+IGNORE\s+INTO\s+", query, re.I))
        if ignored:
            query = re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO", "INSERT INTO", query, count=1, flags=re.I)
            query = query.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"
        return query

    def execute(self, query, params=()):
        return self._connection.execute(self._sql(query), params, prepare=False)

    def executemany(self, query, rows):
        cursor = self._connection.cursor()
        cursor.executemany(self._sql(query), rows)
        return cursor

    def executescript(self, script):
        # Project DDL scripts contain simple statements separated by semicolons.
        for statement in script.split(";"):
            if statement.strip():
                self.execute(statement)

    def commit(self):
        self._connection.commit()

    def rollback(self):
        self._connection.rollback()

    def close(self):
        self._connection.close()

    def __enter__(self):
        self._connection.__enter__()
        return self

    def __exit__(self, exc_type, exc, traceback):
        return self._connection.__exit__(exc_type, exc, traceback)


def using_postgres():
    return bool(os.getenv("DATABASE_URL", "").strip())


def connect_database(sqlite_path=None, timeout=5):
    dsn = os.getenv("DATABASE_URL", "").strip()
    if dsn:
        return PostgresConnection(dsn, timeout=timeout)
    if sqlite_path is None:
        raise RuntimeError("DATABASE_URL is required when no SQLite path is supplied")
    connection = sqlite3.connect(str(sqlite_path), timeout=timeout)
    connection.row_factory = sqlite3.Row
    return connection
