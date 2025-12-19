import os
import tkinter as tk
from tkinter import simpledialog
from login_window import LoginWindow
from initialize_auth import initialize_auth_table

def main():
    """Main entry point"""
    # Prompt for DB password (stores for this process only)
    root = tk.Tk()
    root.withdraw()
    pw = simpledialog.askstring("Database Password", "Enter DB password for 'postgres':", show="*", parent=root)
    root.destroy()
    if pw:
        os.environ["DB_PASSWORD"] = pw

    # Initialize authentication system (if any)
    try:
        initialize_auth_table()
    except Exception:
        pass

    # Start login window
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()