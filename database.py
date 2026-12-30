
import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).with_name("examease.db")


def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            subject_code TEXT PRIMARY KEY,
            subject_name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            student_id TEXT,
            subject_code TEXT,
            PRIMARY KEY (student_id, subject_code),
            FOREIGN KEY (student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE,
            FOREIGN KEY (subject_code)
                REFERENCES subjects(subject_code)
                ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id TEXT PRIMARY KEY,
            room_name TEXT NOT NULL,
            capacity INTEGER NOT NULL CHECK(capacity > 0)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exam_slots (
            slot_id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            time TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database created successfully!")
