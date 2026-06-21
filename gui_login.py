"""
gui_login.py
------------
The login screen. Pure GUI code -- it never touches SQL directly, it only
calls auth.validate_login(). When login succeeds, it closes itself and
opens the dashboard from gui_dashboard.py.
"""

import tkinter as tk
from tkinter import messagebox
import auth
import gui_dashboard


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Academic Portal - Login")
        self.root.geometry("380x260")
        self.root.resizable(False, False)

        self.build_widgets()

    def build_widgets(self):
        title_label = tk.Label(
            self.root, text="Student Academic Portal",
            font=("Helvetica", 14, "bold")
        )
        title_label.pack(pady=(25, 5))

        subtitle_label = tk.Label(self.root, text="Please log in to continue")
        subtitle_label.pack(pady=(0, 15))

        form_frame = tk.Frame(self.root)
        form_frame.pack()

        tk.Label(form_frame, text="Username:").grid(row=0, column=0, sticky="e", padx=5, pady=8)
        self.username_entry = tk.Entry(form_frame, width=25)
        self.username_entry.grid(row=0, column=1, padx=5, pady=8)

        tk.Label(form_frame, text="Password:").grid(row=1, column=0, sticky="e", padx=5, pady=8)
        self.password_entry = tk.Entry(form_frame, width=25, show="*")
        self.password_entry.grid(row=1, column=1, padx=5, pady=8)

        self.status_label = tk.Label(self.root, text="", fg="red")
        self.status_label.pack(pady=(5, 0))

        login_button = tk.Button(self.root, text="Login", width=15, command=self.handle_login)
        login_button.pack(pady=15)

        forgot_password_label = tk.Label(
            self.root, text="Forgot password?", fg="blue", cursor="hand2"
        )
        forgot_password_label.pack()
        forgot_password_label.bind("<Button-1>", self.handle_forgot_password)

        # Let Enter key submit the form too
        self.root.bind("<Return>", lambda event: self.handle_login())

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            self.status_label.config(text="Please enter both username and password.")
            return

        if auth.validate_login(username, password):
            self.status_label.config(text="")
            self.open_dashboard()
        else:
            self.status_label.config(text="Incorrect username or password.")
            self.password_entry.delete(0, tk.END)

    def handle_forgot_password(self, event):
        messagebox.showinfo(
            "Forgot password",
            "Please contact your system administrator to reset your password.\n\n"
            "(Default demo login -> username: admin   password: admin123)"
        )

    def open_dashboard(self):
        self.root.destroy()
        dashboard_root = tk.Tk()
        gui_dashboard.DashboardWindow(dashboard_root)
        dashboard_root.mainloop()
