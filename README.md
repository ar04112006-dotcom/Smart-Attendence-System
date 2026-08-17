# Smart Attendance Monitoring System

A beginner-friendly Flask + SQLite college project for digital attendance management.

## Features

- Student registration
- Dashboard with present/absent statistics
- Daily attendance marking
- Duplicate-safe attendance records
- Attendance history by date
- Attendance summary report
- Responsive Bootstrap UI
- SQLite database
- JSON API endpoint for students

## Important project note

This version is designed to be easy to run and demonstrate. It does **not** claim to perform biometric face recognition. The attendance screen can be extended with a camera/face-recognition module after obtaining appropriate consent and following your institution's privacy rules.

## Requirements

- Python 3.10+
- pip

## Run on Windows

1. Open Command Prompt in this folder.
2. Create a virtual environment:

   python -m venv venv

3. Activate it:

   venv\Scripts\activate

4. Install dependencies:

   pip install -r requirements.txt

5. Start the application:

   python app.py

6. Open:

   http://127.0.0.1:5000

## Run on Linux/macOS

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000

## Suggested demo

1. Open Students.
2. Add 5–10 sample students.
3. Open Attendance.
4. Mark students present.
5. Change the date to inspect historical records.
6. Open Reports to show attendance totals.
7. Use the Dashboard to demonstrate statistics.

## Database

The SQLite database is created automatically at:

data/attendance.db

## Suggested viva explanation

Frontend:
HTML + Bootstrap + JavaScript

Backend:
Python Flask

Database:
SQLite

Core idea:
Students are registered in the database. Attendance is stored once per student per day. The dashboard calculates present, absent and attendance percentage from the stored records.

## Future enhancements

- Camera-based identification with explicit consent
- QR-code attendance
- Teacher/admin authentication
- CSV/PDF export
- Email notifications
- Cloud deployment
- Role-based access
- Audit logs
