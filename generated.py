import sqlite3
from typing import List, Dict, Optional

DB_PATH = "attendance.db"


def get_connection(path: str = DB_PATH) -> sqlite3.Connection:
	"""Return a sqlite3 connection with sensible defaults enabled.

	- Enables foreign key enforcement for the connection.
	- Sets row_factory to sqlite3.Row for dict-like access to results.
	"""
	conn = sqlite3.connect(path)
	conn.execute("PRAGMA foreign_keys = ON")
	conn.row_factory = sqlite3.Row
	return conn


def init_db(path: str = DB_PATH) -> None:
	"""Create the students and attendance tables if they don't exist."""
	create_students = """
	CREATE TABLE IF NOT EXISTS students (
		student_id TEXT PRIMARY KEY,
		name TEXT NOT NULL
	)
	"""

	create_attendance = """
	CREATE TABLE IF NOT EXISTS attendance (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		student_id TEXT NOT NULL,
		scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
		FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
	)
	"""

	create_indexes = [
		"CREATE INDEX IF NOT EXISTS idx_attendance_student ON attendance(student_id)",
		"CREATE INDEX IF NOT EXISTS idx_attendance_time ON attendance(scan_time)"
	]

	with get_connection(path) as conn:
		cur = conn.cursor()
		cur.execute(create_students)
		cur.execute(create_attendance)
		for sql in create_indexes:
			cur.execute(sql)
		conn.commit()


def add_student(student_id: str, name: str, path: str = DB_PATH) -> None:
	"""Insert a student. Uses INSERT OR IGNORE so repeated calls are safe."""
	with get_connection(path) as conn:
		conn.execute(
			"INSERT OR REPLACE INTO students (student_id, name) VALUES (?, ?)",
			(student_id, name),
		)
		conn.commit()


def record_scan(student_id: str, path: str = DB_PATH) -> int:
	"""Record a scan for a student_id. Returns the new attendance row id.

	Raises sqlite3.IntegrityError if student_id doesn't exist (foreign key enforced).
	"""
	with get_connection(path) as conn:
		cur = conn.cursor()
		cur.execute("INSERT INTO attendance (student_id) VALUES (?)", (student_id,))
		conn.commit()
		return cur.lastrowid


def get_recent_attendance(limit: int = 10, path: str = DB_PATH) -> List[Dict]:
	"""Return recent attendance rows joined with student names."""
	sql = """
	SELECT a.id, a.student_id, s.name, a.scan_time
	FROM attendance a
	LEFT JOIN students s ON a.student_id = s.student_id
	ORDER BY a.scan_time DESC
	LIMIT ?
	"""
	with get_connection(path) as conn:
		cur = conn.execute(sql, (limit,))
		return [dict(row) for row in cur.fetchall()]


def list_students(path: str = DB_PATH) -> List[Dict]:
	with get_connection(path) as conn:
		cur = conn.execute("SELECT student_id, name FROM students ORDER BY name")
		return [dict(r) for r in cur.fetchall()]


if __name__ == "__main__":
	# Quick demo when run directly
	init_db()
	print("Database initialized at", DB_PATH)
	# Add a sample student and record a sample scan
	try:
		add_student("S001", "Alice Example")
		rowid = record_scan("S001")
		print(f"Recorded scan id={rowid} for S001")
		print("Recent attendance:")
		for r in get_recent_attendance(5):
			print(r)
	except Exception as e:
		print("Demo failed:", e)