import psycopg2
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
from config import db_password

# -----------------------------------------
# DATABASE CONNECTION WITH ERROR HANDLING
# -----------------------------------------
def connect_db():
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password, 
            host="localhost",
            port="5432"
        )
        return conn
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not connect to database:\n{e}")
        return None


def fetch_all(query, params=None):
    conn = None
    try:
        conn = connect_db()
        if conn is None:
            return []

        cur = conn.cursor()
        cur.execute(query, params or ())
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    except Exception as e:
        if conn:
            conn.close()
        messagebox.showerror("Query Error", f"Database query failed:\n{e}")
        return []


# -----------------------------------------
# SUBJECT MAPPING (based on your dataset)
# -----------------------------------------
SUBJECT_MAP = {
    "Mathematics": ("math_assignment", "math_test", "math_exam"),
    "English": ("english_assignment", "english_test", "english_exam"),
    "Basic Science": ("basic_science_assignment", "basic_science_test", "basic_science_exam"),
    "Basic Tech": ("basic_tech_assignment", "basic_tech_test", "basic_tech_exam"),
    "Social Studies": ("social_studies_assignment", "social_studies_test", "social_studies_exam"),
    "Civic Education": ("civic_assignment", "civic_test", "civic_exam"),
    "Business Studies": ("business_assignment", "business_test", "business_exam"),
    "Agric Science": ("agric_assignment", "agric_test", "agric_exam"),
    "Computer Studies": ("computer_assignment", "computer_test", "computer_exam"),
    "Religion": ("religion_assignment", "religion_test", "religion_exam")
}


ALL_COLUMNS = [
    "student_id", "class", "attendance",
    "math_assignment", "math_test", "math_exam",
    "english_assignment", "english_test", "english_exam",
    "basic_science_assignment", "basic_science_test", "basic_science_exam",
    "basic_tech_assignment", "basic_tech_test", "basic_tech_exam",
    "social_studies_assignment", "social_studies_test", "social_studies_exam",
    "civic_assignment", "civic_test", "civic_exam",
    "business_assignment", "business_test", "business_exam",
    "agric_assignment", "agric_test", "agric_exam",
    "computer_assignment", "computer_test", "computer_exam",
    "religion_assignment", "religion_test", "religion_exam"
]



# -----------------------------------------
# MAIN GUI APPLICATION
# -----------------------------------------

class Dashboard:
    def __init__(self, root, auth, parent_window):
        self.root = root
        self.auth = auth
        self.parent_window = parent_window
        self.root.title("Student Performance Dashboard")
        self.root.geometry("1000x650")
 # Create role-based menu bar
        self.create_menu_bar()

        logout_btn = tk.Button(
            self.root,
            text="Logout",
            bg="#e74c3c",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.logout
        )
        logout_btn.pack(pady=5)

        tk.Label(
            self.root,
            text="Welcome To The Student Performance Dashboard (Using student_scores Table)",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        # ---------------- Controls ----------------
        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=10, pady=5)

        tk.Label(controls, text="Class:").grid(row=0, column=0, padx=5)
        self.class_var = tk.StringVar()
        try:
            classes = self.get_classes()
        except:
            classes = []

        self.class_cb = ttk.Combobox(
            controls, textvariable=self.class_var,
            values=classes, width=20, state="readonly"
        )
        self.class_cb.grid(row=0, column=1, padx=5)
        self.class_cb.bind("<<ComboboxSelected>>", self.load_students)
        
        tk.Label(controls, text="Student ID:").grid(row=0, column=2, padx=5)
        self.student_var = tk.StringVar()
        self.student_cb = ttk.Combobox(
            controls, textvariable=self.student_var,
            values=[], width=20, state="readonly"
        )
        self.student_cb.grid(row=0, column=3, padx=5)

        tk.Button(
            controls, text="Load Report Card",
            command=self.load_report_card
        ).grid(row=0, column=4, padx=10)

        tk.Button(
            controls, text="Show Chart",
            command=self.show_chart
        ).grid(row=0, column=5, padx=10)

        # ---------------- Table ----------------
        table_frame = tk.LabelFrame(self.root, text="Report Card")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("Subject", "Assignment", "Test", "Exam", "Total")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180)

        self.tree.pack(fill="both", expand=True)

        # Summary
        self.summary_label = tk.Label(self.root, text="", anchor="w")
        self.summary_label.pack(fill="x", padx=10, pady=5)

    def create_menu_bar(self):
        """Create a role-based menu bar depending on user role"""
        role = self.auth.role  # admin, teacher, student
        # Debug: print role used to build menu
        try:
            print(f"DEBUG: dashboard.create_menu_bar role={role}")
        except Exception:
            pass

        menubar = tk.Menu(self.root)
        # ------------------ COMMON MENU ------------------
        account_menu = tk.Menu(menubar, tearoff=0)
        account_menu.add_command(label="Logout", command=self.logout)
        account_menu.add_separator()
        account_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="Account", menu=account_menu)

        # ------------------ ADMIN MENU ------------------
        if role == "admin":
            admin_menu = tk.Menu(menubar, tearoff=0)
            admin_menu.add_command(label="Manage Users")
            admin_menu.add_command(label="View All Classes")
            admin_menu.add_command(label="System Settings")
            menubar.add_cascade(label="Admin Panel", menu=admin_menu)

        # ------------------ TEACHER MENU ------------------
        if role == "teacher":
            teacher_menu = tk.Menu(menubar, tearoff=0)
            teacher_menu.add_command(label="Enter Scores")
            teacher_menu.add_command(label="Class Performance")
            teacher_menu.add_command(label="Attendance Records")
            menubar.add_cascade(label="Teacher Tools", menu=teacher_menu)

        # ------------------ STUDENT MENU ------------------
        if role == "student":
            student_menu = tk.Menu(menubar, tearoff=0)
            student_menu.add_command(label="My Report Card")
            student_menu.add_command(label="My Performance Chart")
            student_menu.add_command(label="My Attendance")
            menubar.add_cascade(label="Student Menu", menu=student_menu)

        # ------------------ HELP MENU ------------------
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="User Guide")
        help_menu.add_command(label="About")
        menubar.add_cascade(label="Help", menu=help_menu)

        # Attach menu bar to window
        self.root.config(menu=menubar)


    def logout(self):
        """Return to login window"""
        self.root.destroy()
        self.parent_window.deiconify()

    # -----------------------------------------
    # Load classes from DB
    # -----------------------------------------
    def get_classes(self):
        try:
            rows = fetch_all("SELECT DISTINCT class FROM student_scores ORDER BY class")
            try:
                print(f"DEBUG: get_classes returned {rows}")
            except Exception:
                pass
            return [r[0] for r in rows]
        except Exception as e:
            messagebox.showerror("Error", f"Could not load classes:\n{e}")
            return []

    # -----------------------------------------
    # Load students when class is selected
    # -----------------------------------------
    def load_students(self, event=None):
        try:
            class_name = self.class_var.get()
            rows = fetch_all(
                "SELECT student_id FROM student_scores WHERE class = %s ORDER BY student_id",
                (class_name,)
            )
            students = [str(r[0]) for r in rows]
            self.student_cb["values"] = students
            if students:
                self.student_cb.set(students[0])
        except Exception as e:
            messagebox.showerror("Error", f"Could not load students:\n{e}")

    # -----------------------------------------
    # Load report card for selected student
    # -----------------------------------------
    def load_report_card(self):
        try:
            for row in self.tree.get_children():
                self.tree.delete(row)

            class_name = self.class_var.get()
            student_id = self.student_var.get()

            if not student_id:
                messagebox.showwarning("Input Error", "Select a student first.")
                return

            query = f"""
                SELECT {", ".join(ALL_COLUMNS)}
                FROM student_scores
                WHERE class = %s AND student_id = %s
            """

            rows = fetch_all(query, (class_name, student_id))
            if not rows:
                messagebox.showinfo("No Data", "No record found for this student.")
                return

            row = rows[0]
            col_index = {col: idx for idx, col in enumerate(ALL_COLUMNS)}

            total_score = 0
            subject_count = 0

            for subject, (assignment_col, test_col, exam_col) in SUBJECT_MAP.items():
                assignment = self.get_value(row, col_index, assignment_col)
                test = self.get_value(row, col_index, test_col)
                exam = self.get_value(row, col_index, exam_col)

                subject_total = assignment + test + exam

                self.tree.insert("", "end", values=(
                    subject, assignment, test, exam, subject_total
                ))

                total_score += subject_total
                subject_count += 1

            attendance = self.get_value(row, col_index, "attendance")

            avg_score = total_score / subject_count if subject_count else 0

            self.summary_label.config(
                text=f"Student ID: {student_id} | Class: {class_name} | "
                     f"Attendance: {attendance:.1f}% | Total Score: {total_score:.1f} | "
                     f"Average per Subject: {avg_score:.1f}"
            )

        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load report card:\n{e}")

    def get_value(self, row, col_index, col_name):
        if col_name is None:
            return 0.0
        try:
            val = row[col_index[col_name]]
            return float(val) if val is not None else 0.0
        except:
            return 0.0

    # -----------------------------------------
    # Chart: Total score per subject
    # -----------------------------------------
    def show_chart(self):
        try:
            items = self.tree.get_children()
            if not items:
                messagebox.showinfo("Info", "Load a report card first.")
                return

            subjects = []
            totals = []

            for item in items:
                vals = self.tree.item(item)["values"]
                subjects.append(vals[0])
                totals.append(float(vals[4]))

            plt.figure(figsize=(8, 5))
            plt.bar(subjects, totals, color="purple")
            plt.xticks(rotation=45, ha="right")
            plt.title("Total Score per Subject")
            plt.xlabel("Subject")
            plt.ylabel("Total Score")
            plt.tight_layout()
            plt.show()

        except Exception as e:
            messagebox.showerror("Chart Error", f"Could not generate chart:\n{e}")



