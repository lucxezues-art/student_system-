# Student Academic Portal

A GUI-based Python application built for PROG103 - Principles of Structured
Programming (Limkokwing University of Creative Technology, Sierra Leone).

## Problem and SDG alignment

Many schools in Sierra Leone still track student records on paper or in
scattered spreadsheets, which makes it slow to search records, see
enrollment trends, or produce reports for school management. This system
digitizes student record-keeping into one searchable, filterable,
report-generating tool, aligned with **SDG 4: Quality Education**.

## Current status

This is an actively developed group project. Implemented so far:

- [x] SQLite database with a `students` table and a `users` table
- [x] 20 seeded sample student records
- [x] Login screen with credential validation and a "forgot password" notice
- [x] Dashboard listing all records in a table
- [x] Search by name, course, status, or ID
- [x] Filter by gender and status
- [x] Bar / pie / line charts (`gui_charts.py` + `database.py` aggregates)
- [x] PDF report generation (`reports.py` + `gui_reports.py`) - weekly, monthly, yearly

## Project structure

```
student_academic_portal/
├── main.py            # entry point
├── database.py        # all SQLite queries (schema, seed data, search, filter, aggregates)
├── auth.py             # login credential checking
├── gui_login.py        # login screen
├── gui_dashboard.py    # dashboard: table, search, filters
├── gui_charts.py       # bar / pie / line graphs (embedded matplotlib)
├── reports.py           # PDF report generation logic
├── gui_reports.py      # report type picker window
├── data/                # SQLite database file is created here on first run
├── reports/             # generated PDF reports are saved here (not committed)
├── requirements.txt
├── LICENSE
└── README.md
```

## How to run

1. Make sure you have Python 3.9 or newer installed.
2. Install dependencies (needed for charts and PDF reports):
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python main.py
   ```
4. Log in with the demo account:
   - **Username:** `admin`
   - **Password:** `admin123`

The database and the 20 sample records are created automatically the first
time you run the app. All sample enrollment dates are set in **2026**, spread
across all 12 months (Jan-Dec), so charts and reports reflect a full academic
year.

If you previously ran an older version of the app, outdated records are
refreshed automatically on startup. You can also delete `data/academic_portal.db`
and run the app again for a clean reset.

## Data, privacy, and compliance notes

- Passwords are stored as SHA-256 hashes, never as plain text.
- Student contact information is stored locally in SQLite only; the app
  does not transmit data anywhere.
- The database file is excluded from version control (see `.gitignore`)
  so sample/test data is not committed by accident.

## License

This project is released under the MIT License - see the `LICENSE` file.
