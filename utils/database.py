import sqlite3
import os
from pathlib import Path
from datetime import datetime

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# =====================================================
# PROJECT ROOT DIRECTORY
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# =====================================================
# DATABASE DIRECTORY
# =====================================================

DATABASE_DIR = BASE_DIR / "database"

os.makedirs(
    DATABASE_DIR,
    exist_ok=True
)


# =====================================================
# DATABASE PATH
# =====================================================

DB_NAME = DATABASE_DIR / "complaints.db"


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    conn = sqlite3.connect(
        DB_NAME
    )

    return conn


# =====================================================
# CREATE TABLES
# =====================================================

def create_table():

    conn = get_connection()
    cursor = conn.cursor()


    # =================================================
    # USERS TABLE
    # =================================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password TEXT
    )
    """)


    # =================================================
    # COMPLAINTS TABLE
    # =================================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint TEXT,
        department TEXT,
        confidence REAL,
        date_time TEXT
    )
    """)


    # =================================================
    # CHECK EXISTING COMPLAINT COLUMNS
    # =================================================

    cursor.execute(
        "PRAGMA table_info(complaints)"
    )

    existing_columns = [
        column[1]
        for column in cursor.fetchall()
    ]


    # =================================================
    # ADD LOCATION COLUMNS IF MISSING
    # =================================================

    if "latitude" not in existing_columns:

        cursor.execute("""
        ALTER TABLE complaints
        ADD COLUMN latitude REAL
        """)


    if "longitude" not in existing_columns:

        cursor.execute("""
        ALTER TABLE complaints
        ADD COLUMN longitude REAL
        """)


    if "accuracy" not in existing_columns:

        cursor.execute("""
        ALTER TABLE complaints
        ADD COLUMN accuracy REAL
        """)


    if "address" not in existing_columns:

        cursor.execute("""
        ALTER TABLE complaints
        ADD COLUMN address TEXT
        """)


    if "landmark" not in existing_columns:

        cursor.execute("""
        ALTER TABLE complaints
        ADD COLUMN landmark TEXT
        """)


    # =================================================
    # SAVE CHANGES
    # =================================================

    conn.commit()
    conn.close()


# =====================================================
# INSERT COMPLAINT
# =====================================================

def insert_complaint(
    complaint,
    department,
    confidence,
    latitude=None,
    longitude=None,
    accuracy=None,
    address="",
    landmark=""
):

    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute("""
    INSERT INTO complaints
    (
        complaint,
        department,
        confidence,
        date_time,
        latitude,
        longitude,
        accuracy,
        address,
        landmark
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        complaint,
        department,
        confidence,
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        latitude,
        longitude,
        accuracy,
        address,
        landmark
    ))


    conn.commit()
    conn.close()


# =====================================================
# GET ALL COMPLAINTS
# =====================================================

def get_complaints():

    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT
        id,
        complaint,
        department,
        confidence,
        date_time,
        latitude,
        longitude,
        accuracy,
        address,
        landmark
    FROM complaints
    ORDER BY id DESC
    """)


    data = cursor.fetchall()

    conn.close()

    return data


# =====================================================
# REGISTER USER
# =====================================================

def register_user(
    username,
    email,
    password
):

    conn = get_connection()
    cursor = conn.cursor()


    try:

        hashed_password = (
            generate_password_hash(
                password
            )
        )


        cursor.execute("""
        INSERT INTO users
        (
            username,
            email,
            password
        )
        VALUES (?, ?, ?)
        """,
        (
            username,
            email,
            hashed_password
        ))


        conn.commit()
        conn.close()

        return True


    except sqlite3.IntegrityError:

        conn.close()

        return False


# =====================================================
# LOGIN USER
# =====================================================

def login_user(
    username,
    password
):

    conn = get_connection()
    cursor = conn.cursor()


    cursor.execute("""
    SELECT password
    FROM users
    WHERE username = ?
    """,
    (
        username,
    ))


    user = cursor.fetchone()

    conn.close()


    if user:

        return check_password_hash(
            user[0],
            password
        )


    return False


# =====================================================
# RESET PASSWORD
# =====================================================

def reset_password(
    username,
    new_password
):

    conn = get_connection()
    cursor = conn.cursor()


    hashed_password = (
        generate_password_hash(
            new_password
        )
    )


    cursor.execute("""
    UPDATE users
    SET password = ?
    WHERE username = ?
    """,
    (
        hashed_password,
        username
    ))


    conn.commit()


    updated = cursor.rowcount

    conn.close()


    return updated > 0