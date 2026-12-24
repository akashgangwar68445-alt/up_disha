import json
import uuid

from pathlib import Path
from contextlib import contextmanager
from database_adapter import connect_database, using_postgres


# ================ FILE PATHS ================

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "jansahayak.db"

SCHEMES_PATH = BASE_DIR / "data" / "schemes.json"


# ================ DATABASE CONNECTION ================

@contextmanager
def get_db():

    conn = connect_database(DB_PATH, timeout=10)

    if not using_postgres():
        conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ================ DATABASE INITIALIZATION ================

def init_db():

    # Preserve an invalid empty placeholder file
    if not using_postgres() and DB_PATH.exists():

        size = DB_PATH.stat().st_size

        if 0 < size < 16:

            backup = BASE_DIR / (
                "jansahayak_backup_"
                + uuid.uuid4().hex[:8]
                + ".db"
            )

            DB_PATH.rename(backup)

            print("Old placeholder backed up:", backup.name)

    with get_db() as conn:

        conn.executescript("""

        CREATE TABLE IF NOT EXISTS families (

            family_id TEXT PRIMARY KEY,

            district TEXT NOT NULL,

            state TEXT NOT NULL DEFAULT 'Uttar Pradesh',

            annual_income INTEGER CHECK(annual_income >= 0),

            is_demo INTEGER NOT NULL DEFAULT 1,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS citizens (

            citizen_id TEXT PRIMARY KEY,

            family_id TEXT NOT NULL,

            name TEXT NOT NULL,

            age INTEGER CHECK(age BETWEEN 0 AND 120),

            gender TEXT,

            category TEXT,

            occupation TEXT,

            education TEXT,

            disability INTEGER DEFAULT 0,

            land_owner INTEGER DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (family_id)
            REFERENCES families(family_id)
        );


        CREATE TABLE IF NOT EXISTS schemes (

            scheme_id TEXT PRIMARY KEY,

            name TEXT NOT NULL,

            category TEXT,

            description TEXT,

            eligibility TEXT,

            benefits TEXT,

            documents TEXT,

            official_website TEXT,

            raw_data TEXT NOT NULL,

            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS applications (

            application_id TEXT PRIMARY KEY,

            citizen_id TEXT NOT NULL,

            scheme_id TEXT NOT NULL,

            status TEXT NOT NULL DEFAULT 'draft',

            form_data TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (citizen_id)
            REFERENCES citizens(citizen_id),

            FOREIGN KEY (scheme_id)
            REFERENCES schemes(scheme_id)
        );

        """)

    print("Database initialized successfully")


# ================ SCHEME IMPORT ================

def sync_schemes():

    with open(
        SCHEMES_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        schemes = json.load(file)

    if isinstance(schemes, dict):
        schemes = schemes.get("schemes", [])

    if not isinstance(schemes, list):
        raise ValueError("Invalid schemes.json format")

    count = 0

    with get_db() as conn:

        for scheme in schemes:

            if "id" not in scheme or "name" not in scheme:
                raise ValueError("Scheme ID or name missing")

            conn.execute("""

                INSERT INTO schemes (

                    scheme_id,
                    name,
                    category,
                    description,
                    eligibility,
                    benefits,
                    documents,
                    official_website,
                    raw_data

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(scheme_id) DO UPDATE SET

                    name = excluded.name,
                    category = excluded.category,
                    description = excluded.description,
                    eligibility = excluded.eligibility,
                    benefits = excluded.benefits,
                    documents = excluded.documents,
                    official_website = excluded.official_website,
                    raw_data = excluded.raw_data,
                    updated_at = CURRENT_TIMESTAMP

            """, (

                str(scheme["id"]),

                scheme["name"],

                str(scheme.get("category", "")),

                str(scheme.get("description", "")),

                json.dumps(
                    scheme.get("eligibility", ""),
                    ensure_ascii=False
                ),

                json.dumps(
                    scheme.get("benefits", ""),
                    ensure_ascii=False
                ),

                json.dumps(
                    scheme.get("documents", []),
                    ensure_ascii=False
                ),

                scheme.get("official_website", ""),

                json.dumps(
                    scheme,
                    ensure_ascii=False
                )

            ))

            count += 1

    print("Schemes imported successfully:", count)

    return count


# ================ DEMO FAMILY DATA ================

def create_demo_data():

    with get_db() as conn:

        conn.execute("""

            INSERT OR IGNORE INTO families (

                family_id,
                district,
                state,
                annual_income,
                is_demo

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            "DEMO-FAM-001",
            "Bareilly",
            "Uttar Pradesh",
            120000,
            1

        ))

        citizens = [

            (
                "DEMO-CIT-001",
                "DEMO-FAM-001",
                "Demo Farmer",
                42,
                "Male",
                "OBC",
                "Farmer",
                "Secondary",
                0,
                1
            ),

            (
                "DEMO-CIT-002",
                "DEMO-FAM-001",
                "Demo Student",
                19,
                "Female",
                "OBC",
                "Student",
                "Undergraduate",
                0,
                0
            )

        ]

        conn.executemany("""

            INSERT OR IGNORE INTO citizens (

                citizen_id,
                family_id,
                name,
                age,
                gender,
                category,
                occupation,
                education,
                disability,
                land_owner

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, citizens)

    print("Demo family created successfully")


# ================ FAMILY ID LOOKUP ================

def get_family(family_id):

    with get_db() as conn:

        family = conn.execute("""

            SELECT * FROM families
            WHERE family_id = ?

        """, (family_id,)).fetchone()

        if family is None:
            return None

        members = conn.execute("""

            SELECT * FROM citizens
            WHERE family_id = ?

        """, (family_id,)).fetchall()

        return {

            "family": dict(family),

            "members": [
                dict(member)
                for member in members
            ]
        }


# ================ CITIZEN PROFILE ================

def get_citizen(citizen_id):

    with get_db() as conn:

        citizen = conn.execute("""

            SELECT
                citizens.*,
                families.annual_income,
                families.district,
                families.state

            FROM citizens

            JOIN families

            ON citizens.family_id = families.family_id

            WHERE citizens.citizen_id = ?

        """, (citizen_id,)).fetchone()

        return dict(citizen) if citizen else None


# ================ GET ALL SCHEMES ================

def get_all_schemes():

    with get_db() as conn:

        rows = conn.execute("""

            SELECT raw_data FROM schemes

        """).fetchall()

        return [
            json.loads(row["raw_data"])
            for row in rows
        ]


# ================ GET PARTICULAR SCHEME ================

def get_scheme(scheme_id):

    with get_db() as conn:

        row = conn.execute("""

            SELECT raw_data FROM schemes

            WHERE scheme_id = ?

        """, (str(scheme_id),)).fetchone()

        if row is None:
            return None

        return json.loads(row["raw_data"])


# ================ APPLICATION DRAFT ================

def create_application(
    citizen_id,
    scheme_id,
    form_data=None
):

    application_id = "APP-" + uuid.uuid4().hex

    if form_data is None:
        form_data = {}

    with get_db() as conn:

        conn.execute("""

            INSERT INTO applications (

                application_id,
                citizen_id,
                scheme_id,
                status,
                form_data

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            application_id,

            citizen_id,

            str(scheme_id),

            "draft",

            json.dumps(
                form_data,
                ensure_ascii=False
            )

        ))

    return application_id


# ================ GET APPLICATIONS ================

def get_applications(citizen_id):

    with get_db() as conn:

        rows = conn.execute("""

            SELECT * FROM applications

            WHERE citizen_id = ?

            ORDER BY created_at DESC

        """, (citizen_id,)).fetchall()

        return [dict(row) for row in rows]


# ================ DATABASE STATISTICS ================

def database_stats():

    with get_db() as conn:

        return {

            "families": conn.execute(
                "SELECT COUNT(*) FROM families"
            ).fetchone()[0],

            "citizens": conn.execute(
                "SELECT COUNT(*) FROM citizens"
            ).fetchone()[0],

            "schemes": conn.execute(
                "SELECT COUNT(*) FROM schemes"
            ).fetchone()[0],

            "applications": conn.execute(
                "SELECT COUNT(*) FROM applications"
            ).fetchone()[0]

        }


# ================ SETUP AND TEST ================

if __name__ == "__main__":

    print("\n" + "=" * 50)

    print("UP JANSAHAYAK DATABASE SETUP")

    print("=" * 50)

    init_db()

    sync_schemes()

    create_demo_data()

    print("\nDATABASE STATISTICS:")

    print(
        json.dumps(
            database_stats(),
            indent=4
        )
    )

    print("\nDEMO FAMILY ID LOOKUP:")

    print(
        json.dumps(
            get_family("DEMO-FAM-001"),
            indent=4,
            ensure_ascii=False
        )
    )

    print("\nDATABASE READY")

    print("=" * 50)