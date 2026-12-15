
from pathlib import Path
import re
import sqlite3
from contextlib import contextmanager

import pandas as pd


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "smarthire.db"


# ==================================================
# DATABASE CONNECTION
# ==================================================

@contextmanager
def get_connection():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ==================================================
# RESTORE CAREER SKILLS DATASET
# ==================================================

def ensure_career_skills_dataset():

    table_name = "career_skills_dataset"

    # Check whether the dataset already exists and contains data.
    with get_connection() as con:

        exists = con.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
        """, (table_name,)).fetchone()

        if exists:
            count = con.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()[0]

            # Preserve existing non-empty dataset.
            if count > 0:
                print("Career Skills dataset already exists.")
                return

    # CSV file is stored in the project root.
    csv_path = ROOT / "Career_Skills_Dataset.csv"

    if not csv_path.is_file():
        raise FileNotFoundError(
            f"Career Skills CSV not found: {csv_path}"
        )

    df = pd.read_csv(csv_path)

    if df.empty:
        raise ValueError("Career Skills CSV is empty.")

    required_columns = {
        "career_role",
        "required_skill",
        "required_skill_level",
        "skill_category",
        "importance",
        "example_learning_evidence",
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing CSV columns: {sorted(missing)}"
        )

    # Restore the dataset in SQLite.
    with get_connection() as con:

        df.to_sql(
            table_name,
            con,
            if_exists="replace",
            index=False
        )

    print(
        f"Career Skills dataset restored: {len(df)} records."
    )


# ==================================================
# INITIALIZE DATABASE
# ==================================================

def init_db():

    with get_connection() as con:

        con.executescript("""

        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            display_name TEXT NOT NULL,
            email TEXT UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL UNIQUE,
            degree TEXT,
            graduation_year INTEGER,
            cgpa REAL,
            python_level INTEGER,
            sql_level INTEGER,
            excel_level INTEGER,
            projects_completed INTEGER DEFAULT 0,
            internship_count INTEGER DEFAULT 0,
            career_interest TEXT,
            learning_language TEXT DEFAULT 'English',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS assessments (
            assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            dataset_name TEXT NOT NULL,
            model_name TEXT NOT NULL,
            predicted_label TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS skill_progress (
            skill_progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            skill TEXT NOT NULL,
            current_level INTEGER NOT NULL
                CHECK(current_level BETWEEN 1 AND 5),
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(student_id, skill),
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS learning_tasks (
            task_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            skill TEXT NOT NULL,
            task_title TEXT NOT NULL,
            resource_url TEXT,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'Not started'
                CHECK(status IN (
                    'Not started',
                    'In progress',
                    'Completed'
                )),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
        );

        """)

    # Restore Career Skills data after creating the database tables.
    ensure_career_skills_dataset()


# ==================================================
# SAVE STUDENT PROFILE
# ==================================================

def save_profile(data: dict):

    name = data["display_name"].strip()

    if not name:
        raise ValueError("Student name is required.")

    email = (data.get("email") or "").strip() or None

    with get_connection() as con:

        if email:
            con.execute("""
                INSERT INTO students(display_name, email)
                VALUES (?, ?)
                ON CONFLICT(email)
                DO UPDATE SET
                    display_name = excluded.display_name
            """, (name, email))

            student = con.execute(
                "SELECT student_id FROM students WHERE email = ?",
                (email,)
            ).fetchone()

        else:
            cur = con.execute(
                "INSERT INTO students(display_name) VALUES (?)",
                (name,)
            )

            student_id = cur.lastrowid

            student = con.execute(
                "SELECT student_id FROM students WHERE student_id = ?",
                (student_id,)
            ).fetchone()

        sid = student["student_id"]

        con.execute("""
            INSERT INTO profiles (
                student_id,
                degree,
                graduation_year,
                cgpa,
                python_level,
                sql_level,
                excel_level,
                projects_completed,
                internship_count,
                career_interest,
                learning_language
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id)
            DO UPDATE SET
                degree = excluded.degree,
                graduation_year = excluded.graduation_year,
                cgpa = excluded.cgpa,
                python_level = excluded.python_level,
                sql_level = excluded.sql_level,
                excel_level = excluded.excel_level,
                projects_completed = excluded.projects_completed,
                internship_count = excluded.internship_count,
                career_interest = excluded.career_interest,
                learning_language = excluded.learning_language,
                updated_at = CURRENT_TIMESTAMP
        """, (
            sid,
            data.get("degree"),
            data.get("graduation_year"),
            data.get("cgpa"),
            data.get("python_level"),
            data.get("sql_level"),
            data.get("excel_level"),
            data.get("projects_completed", 0),
            data.get("internship_count", 0),
            data.get("career_interest"),
            data.get("learning_language", "English")
        ))

        return sid


# ==================================================
# GET STUDENT PROFILE
# ==================================================

def get_profile(student_id):

    with get_connection() as con:

        row = con.execute("""
            SELECT
                students.student_id,
                students.display_name,
                students.email,
                profiles.*
            FROM students
            LEFT JOIN profiles
                ON students.student_id = profiles.student_id
            WHERE students.student_id = ?
        """, (student_id,)).fetchone()

        return dict(row) if row else None


# ==================================================
# SAVE ASSESSMENT RESULT
# ==================================================

def save_assessment(
    student_id,
    dataset_name,
    model_name,
    predicted_label
):

    with get_connection() as con:

        cur = con.execute("""
            INSERT INTO assessments (
                student_id,
                dataset_name,
                model_name,
                predicted_label
            )
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            dataset_name,
            model_name,
            str(predicted_label)
        ))

        return cur.lastrowid


# ==================================================
# GET ASSESSMENT HISTORY
# ==================================================

def get_assessments(student_id):

    with get_connection() as con:

        rows = con.execute("""
            SELECT *
            FROM assessments
            WHERE student_id = ?
            ORDER BY created_at DESC
        """, (student_id,)).fetchall()

        return [dict(row) for row in rows]


# ==================================================
# SAVE OR UPDATE SKILL PROGRESS
# ==================================================

def save_skill_progress(student_id, skill, current_level):

    if not 1 <= int(current_level) <= 5:
        raise ValueError("Skill level must be between 1 and 5.")

    with get_connection() as con:

        con.execute("""
            INSERT INTO skill_progress (
                student_id,
                skill,
                current_level
            )
            VALUES (?, ?, ?)

            ON CONFLICT(student_id, skill)
            DO UPDATE SET
                current_level = excluded.current_level,
                updated_at = CURRENT_TIMESTAMP
        """, (
            student_id,
            skill.strip(),
            int(current_level)
        ))


# ==================================================
# GET SKILL PROGRESS
# ==================================================

def get_skill_progress(student_id):

    with get_connection() as con:

        rows = con.execute("""
            SELECT *
            FROM skill_progress
            WHERE student_id = ?
            ORDER BY skill
        """, (student_id,)).fetchall()

        return [dict(row) for row in rows]


# ==================================================
# ADD LEARNING TASK
# ==================================================

def add_learning_task(
    student_id,
    skill,
    task_title,
    resource_url=None,
    due_date=None
):

    with get_connection() as con:

        cur = con.execute("""
            INSERT INTO learning_tasks (
                student_id,
                skill,
                task_title,
                resource_url,
                due_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            student_id,
            skill,
            task_title,
            resource_url,
            due_date
        ))

        return cur.lastrowid


# ==================================================
# GET LEARNING TASKS
# ==================================================

def get_learning_tasks(student_id):

    with get_connection() as con:

        rows = con.execute("""
            SELECT *
            FROM learning_tasks
            WHERE student_id = ?
            ORDER BY created_at DESC
        """, (student_id,)).fetchall()

        return [dict(row) for row in rows]


# ==================================================
# UPDATE LEARNING TASK STATUS
# ==================================================

def update_task_status(task_id, status):

    allowed_statuses = [
        "Not started",
        "In progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid task status.")

    with get_connection() as con:

        cur = con.execute("""
            UPDATE learning_tasks
            SET status = ?
            WHERE task_id = ?
        """, (status, task_id))

        return cur.rowcount > 0


# ==================================================
# DASHBOARD STATISTICS
# ==================================================

def get_dashboard_stats():

    with get_connection() as con:

        students = con.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        assessments = con.execute(
            "SELECT COUNT(*) FROM assessments"
        ).fetchone()[0]

        tasks = con.execute(
            "SELECT COUNT(*) FROM learning_tasks"
        ).fetchone()[0]

        completed = con.execute("""
            SELECT COUNT(*)
            FROM learning_tasks
            WHERE status = 'Completed'
        """).fetchone()[0]

    return students, assessments, tasks, completed


# ==================================================
# IMPORT DATASET INTO SQLITE
# ==================================================

def import_dataframe_to_sql(df: pd.DataFrame, table_name: str):

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError("Invalid SQL table name.")

    if df.empty:
        raise ValueError("Cannot import an empty dataset.")

    with get_connection() as con:

        df.to_sql(
            table_name,
            con,
            if_exists="replace",
            index=False
        )


# ==================================================
# LIST IMPORTED DATASETS
# ==================================================

def list_imported_tables():

    with get_connection() as con:

        rows = con.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

    return [row["name"] for row in rows]


# ==================================================
# GET DATASET FROM SQLITE
# ==================================================

def get_imported_dataset(table_name):

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError("Invalid SQL table name.")

    with get_connection() as con:

        exists = con.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = ?
        """, (table_name,)).fetchone()

        if not exists:
            raise ValueError("Dataset table does not exist.")

        return pd.read_sql_query(
            f'SELECT * FROM "{table_name}"',
            con
        )


# ==================================================
# GET PROFILE USING EMAIL
# ==================================================

def get_profile_by_email(email):

    if not email:
        return None

    with get_connection() as con:

        row = con.execute("""
            SELECT
                students.student_id,
                students.display_name,
                students.email,
                profiles.degree,
                profiles.graduation_year,
                profiles.cgpa,
                profiles.python_level,
                profiles.sql_level,
                profiles.excel_level,
                profiles.projects_completed,
                profiles.internship_count,
                profiles.career_interest,
                profiles.learning_language
            FROM students
            LEFT JOIN profiles
                ON students.student_id = profiles.student_id
            WHERE lower(students.email) = lower(?)
        """, (email.strip(),)).fetchone()

        return dict(row) if row else None
