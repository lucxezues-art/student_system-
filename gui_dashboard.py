"""
gui_dashboard.py
-----------------
The main dashboard. Shows the student records table, search, and filters.
Opens charts and PDF reports in separate windows. All data access goes
through database.py — no raw SQL here.
"""

import tkinter as tk
from tkinter import ttk

import database
import gui_charts
import gui_login
import gui_reports

COLUMNS = ("id", "full_name", "gender", "course", "average_score", "status", "contact", "date_enrolled")
COLUMN_LABELS = {
    "id": "ID",
    "full_name": "Full name",
    "gender": "Gender",
    "course": "Course",
    "average_score": "Avg score",
    "status": "Status",
    "contact": "Contact",
    "date_enrolled": "Date enrolled",
}


class DashboardWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Academic Portal - Dashboard")
        self.root.geometry("900x520")

        self.build_widgets()
        self.refresh_table(self.fetch_records())

    def build_widgets(self):
        self.build_top_bar()
        self.build_filter_bar()
        self.build_table()
        self.build_bottom_bar()

    def build_top_bar(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill="x", padx=10, pady=(10, 5))

        tk.Label(top_frame, text="Student Records", font=("Helvetica", 13, "bold")).pack(side="left")

        tk.Label(top_frame, text="Search:").pack(side="left", padx=(20, 5))
        self.search_entry = tk.Entry(top_frame, width=25)
        self.search_entry.pack(side="left")
        self.search_entry.bind("<Return>", lambda event: self.apply_query())

        tk.Button(top_frame, text="Search", command=self.apply_query).pack(side="left", padx=5)
        tk.Button(top_frame, text="Reset", command=self.handle_reset).pack(side="left")

    def build_filter_bar(self):
        filter_frame = tk.Frame(self.root)
        filter_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(filter_frame, text="Filter by gender:").pack(side="left")
        self.gender_filter = ttk.Combobox(
            filter_frame, values=["All", "Male", "Female"], width=10, state="readonly"
        )
        self.gender_filter.set("All")
        self.gender_filter.pack(side="left", padx=(5, 15))

        tk.Label(filter_frame, text="Filter by status:").pack(side="left")
        self.status_filter = ttk.Combobox(
            filter_frame, values=["All", "Active", "Inactive", "Pending"], width=10, state="readonly"
        )
        self.status_filter.set("All")
        self.status_filter.pack(side="left", padx=(5, 15))

        tk.Button(filter_frame, text="Apply filters", command=self.apply_query).pack(side="left")

    def build_table(self):
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10)

        self.tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings")
        for column in COLUMNS:
            self.tree.heading(column, text=COLUMN_LABELS[column])
            self.tree.column(column, width=100, anchor="center")
        self.tree.column("full_name", width=150, anchor="w")
        self.tree.column("course", width=150, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.record_count_label = tk.Label(self.root, text="")
        self.record_count_label.pack(anchor="w", padx=10, pady=(5, 0))

    def build_bottom_bar(self):
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(bottom_frame, text="View charts", command=self.open_charts).pack(side="left")
        tk.Button(bottom_frame, text="Generate report", command=self.open_reports).pack(side="left", padx=10)
        tk.Button(bottom_frame, text="Logout", command=self.handle_logout).pack(side="right")
        tk.Button(bottom_frame, text="Exit", command=self.root.quit).pack(side="right", padx=10)

    def fetch_records(self):
        keyword = self.search_entry.get().strip()
        return database.query_students(
            keyword=keyword or None,
            gender=self.gender_filter.get(),
            status=self.status_filter.get(),
        )

    def refresh_table(self, records):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for record in records:
            self.tree.insert("", "end", values=(
                record["id"],
                record["full_name"],
                record["gender"],
                record["course"],
                record["average_score"],
                record["status"],
                record["contact"],
                record["date_enrolled"],
            ))

        self.record_count_label.config(text=f"Showing {len(records)} record(s)")

    def apply_query(self):
        self.refresh_table(self.fetch_records())

    def handle_reset(self):
        self.search_entry.delete(0, tk.END)
        self.gender_filter.set("All")
        self.status_filter.set("All")
        self.apply_query()

    def open_charts(self):
        charts_root = tk.Toplevel(self.root)
        gui_charts.ChartsWindow(charts_root)

    def open_reports(self):
        reports_root = tk.Toplevel(self.root)
        gui_reports.ReportsWindow(reports_root)

    def handle_logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        gui_login.LoginWindow(login_root)
        login_root.mainloop()
