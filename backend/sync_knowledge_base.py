import json
import sqlite3
from pathlib import Path
from datetime import datetime

from database import (
    get_db,
    sync_schemes,
    get_all_schemes
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "schemes.json"


def snapshot(connection):

    result = {}

    tables = connection.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table'"
    ).fetchall()

    for row in tables:

        name = row[0]

        if name == "schemes" or name.startswith("sqlite_"):
            continue

        quoted = '"' + name.replace('"', '""') + '"'

        rows = connection.execute(
            f"SELECT * FROM {quoted}"
        ).fetchall()

        result[name] = sorted(
            repr(tuple(row))
            for row in rows
        )

    return result


def main():

    raw = json.loads(
        DATA.read_text(encoding="utf-8-sig")
    )

    schemes = (
        raw["schemes"]
        if isinstance(raw, dict)
        else raw
    )

    expected = {
        str(s["id"]): s
        for s in schemes
    }

    if len(schemes) != 70 or len(expected) != 70:

        raise SystemExit(
            "ERROR: Expected 70 unique schemes."
        )

    backup_folder = ROOT / "backups"

    backup_folder.mkdir(exist_ok=True)

    backup_path = backup_folder / (
        "database_before_sync_"
        + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
        + ".db"
    )

    # CORRECT CONTEXT MANAGER USAGE

    with get_db() as connection:

        database_path = connection.execute(
            "PRAGMA database_list"
        ).fetchone()[2]

        if not database_path:

            raise SystemExit(
                "Database path unavailable."
            )

        before = snapshot(connection)

        with sqlite3.connect(backup_path) as backup:

            connection.backup(backup)

    print("DATABASE BACKUP CREATED")

    try:

        print(
            "SCHEMES BEFORE SYNC:",
            len(get_all_schemes())
        )

        sync_schemes()

        updated = get_all_schemes()

        actual = {
            str(s["id"]): s
            for s in updated
        }

        if len(updated) != 70:

            raise RuntimeError(
                "SQLite scheme count is not 70."
            )

        if set(actual) != set(expected):

            raise RuntimeError(
                "Scheme IDs do not match."
            )

        for scheme_id, scheme in expected.items():

            for field in (
                "benefits",
                "eligibility",
                "documents",
                "application_steps"
            ):

                if actual[scheme_id].get(field) != scheme.get(field):

                    raise RuntimeError(
                        f"Data mismatch: {scheme_id}, {field}"
                    )

        with get_db() as connection:

            after = snapshot(connection)

        if before != after:

            raise RuntimeError(
                "Existing non-scheme records changed."
            )

    except Exception as error:

        print("SYNC ERROR:", error)

        with sqlite3.connect(backup_path) as backup:

            with sqlite3.connect(database_path) as target:

                backup.backup(target)

        print("ORIGINAL DATABASE RESTORED")

        raise SystemExit(1)

    print("=" * 50)

    print("TOTAL JSON SCHEMES:", len(schemes))

    print("TOTAL SQLITE SCHEMES:", len(updated))

    print("ALL SCHEME IDs MATCH")

    print("DETAILED INFORMATION VERIFIED AGAINST JSON")

    print("CITIZEN DATA PRESERVED")

    print("APPLICATION DATA PRESERVED")

    print("DATABASE SYNCHRONIZATION SUCCESSFUL")

    print("=" * 50)


if __name__ == "__main__":

    main()