"""
main.py
-------
Entry point for the Student Academic Portal.
Run this file to start the application: python main.py

Startup sequence:
  1. Create the database tables if they don't exist yet.
  2. Seed 20 sample student records the first time the app runs.
  3. Seed the default admin login the first time the app runs.
  4. Open the login window.
"""

import tkinter as tk
import database
import auth
import gui_login


def initialize_application():
    database.create_tables()
    database.seed_students_if_empty()
    auth.seed_default_user()


def main():
    initialize_application()
    root = tk.Tk()
    gui_login.LoginWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
