import sqlite3
from datetime import datetime
#import os

#if os.path.exists('attendance.db'):
#    os.remove('attendance.db')

conn = sqlite3.connect('attendance.db')
cursor = conn.cursor()
#student lists
cursor.execute("""create table if not exists students(
        student_id integer primary key,
        student_names text
)""")
#actual attendance db
cursor.execute("""create table if not exists attendance(
        student_id integer primary key,
        student_names text,
        time_in text default null,
        status text default 'N/A',
        foreign key (student_id) references students(student_id)
)""")
conn.commit()
conn.close()

def add_student(student_ID,student_name):
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("""
                   insert or ignore into students (student_id, student_names)
                   values(?, ?)
                   """, (student_ID,student_name))
    cursor.execute("""
                   insert or ignore into attendance (student_id, student_names)
                   values(?, ?)
                   """, (student_ID,student_name))
    conn.commit()
    conn.close()
    print(f" Added student {student_name} ({student_ID})")

def record_attendance(student_id):
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("select student_names from students where student_id = ?", (student_id))
    student = cursor.fetchone()

    if not student:
        print("Unregistered ID. Students not found.")
        conn.close()
        return

    cursor.execute("select * from attendance where student_id = ?", (student_id))
    already_present = cursor.fetchone()
    time_in = datetime.now().strftime("%Y-%m-%D %H:%M:%S")

    if already_present:
        print(f'{already_present[1]} already scanned today at {already_present[2]}.')
    else:
        cursor.execute("update attendance set time_in = ?, status = ? where student_id = ?",
        (time_in, "Present", student_id))
    conn.commit()
    conn.close()
    print(f'{student[0]} is present')

record_attendance(20244775)


