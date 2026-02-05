import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "students.db")

class SQLiteRepo:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            major TEXT NOT NULL
        )
        """)
        self.conn.commit()

    def list_students(self):
        self.cursor.execute("SELECT id, name, age, major FROM students ORDER BY id DESC")
        return self.cursor.fetchall()

    def add_student(self, name: str, age: int, major: str) -> int:
        self.cursor.execute(
            "INSERT INTO students (name, age, major) VALUES (?, ?, ?)",
            (name, age, major)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def update_student(self, student_id: int, name: str, age: int, major: str):
        self.cursor.execute(
            "UPDATE students SET name=?, age=?, major=? WHERE id=?",
            (name, age, major, student_id)
        )
        self.conn.commit()

    def delete_student(self, student_id: int):
        self.cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
        self.conn.commit()

    def close(self):
        try:
            self.conn.close()
        except:
            pass
