"""
gui_reports.py
---------------
Small window letting the user choose which PDF report to generate.
The actual PDF building lives in reports.py -- this file only handles
the buttons and the "open the file" prompt.
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox

import reports


class ReportsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Academic Portal - Generate Report")
        self.root.geometry("380x230")
        self.root.resizable(False, False)
        self.build_widgets()

    def build_widgets(self):
        tk.Label(
            self.root, text="Choose a report to generate",
            font=("Helvetica", 12, "bold")
        ).pack(pady=(20, 15))

        tk.Button(self.root, text="Weekly report", width=22,
                  command=lambda: self.handle_generate("weekly")).pack(pady=5)
        tk.Button(self.root, text="Monthly report", width=22,
                  command=lambda: self.handle_generate("monthly")).pack(pady=5)
        tk.Button(self.root, text="Yearly report", width=22,
                  command=lambda: self.handle_generate("yearly")).pack(pady=5)

        tk.Button(self.root, text="Close", width=22, command=self.root.destroy).pack(pady=(15, 5))

    def handle_generate(self, report_type):
        try:
            file_path = reports.generate_pdf_report(report_type)
        except Exception as error:
            messagebox.showerror("Error", f"Could not generate report:\n{error}")
            return

        should_open = messagebox.askyesno(
            "Report generated",
            f"Saved to:\n{file_path}\n\nOpen it now?"
        )
        if should_open:
            self.open_file(file_path)

    def open_file(self, file_path):
        try:
            if sys.platform.startswith("darwin"):
                subprocess.call(("open", file_path))
            elif sys.platform.startswith("win"):
                os.startfile(file_path)
            else:
                subprocess.call(("xdg-open", file_path))
        except Exception:
            messagebox.showinfo("Saved", f"The report was saved to:\n{file_path}")
