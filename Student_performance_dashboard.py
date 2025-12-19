import psycopg2
from psycopg2 import sql, Error
from config import db_password
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import statistics

csv_path = "student_performance_dataset.csv"

def create_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="studentdb",
            user="postgres",
            password=db_password
        )
        return conn
    except Error as e:
        print("❌ Database connection failed:", e)
        return None


def create_table():
    create_table_query = """
        CREATE TABLE IF NOT EXISTS student_performance_dataset (
            student_id INT PRIMARY KEY,
            class VARCHAR(50),
            attendance_percentage DECIMAL(5,2),

            -- Exam scores
            math_exam DECIMAL(5,2),
            english_exam DECIMAL(5,2),
            basic_science_exam DECIMAL(5,2),
            basic_tech_exam DECIMAL(5,2),
            social_studies_exam DECIMAL(5,2),
            civic_exam DECIMAL(5,2),
            business_exam DECIMAL(5,2),
            agric_exam DECIMAL(5,2),
            computer_exam DECIMAL(5,2),
            religion_exam DECIMAL(5,2),

            -- Assignment scores
            math_assignment DECIMAL(5,2),
            english_assignment DECIMAL(5,2),
            basic_science_assignment DECIMAL(5,2),
            basic_tech_assignment DECIMAL(5,2),
            social_studies_assignment DECIMAL(5,2),
            civic_assignment DECIMAL(5,2),
            business_assignment DECIMAL(5,2),
            agric_assignment DECIMAL(5,2),
            computer_assignment DECIMAL(5,2),
            religion_assignment DECIMAL(5,2),

            -- Test scores
            math_test DECIMAL(5,2),
            english_test DECIMAL(5,2),
            basic_science_test DECIMAL(5,2),
            basic_tech_test DECIMAL(5,2),
            social_studies_test DECIMAL(5,2),
            civic_test DECIMAL(5,2),
            business_test DECIMAL(5,2),
            agric_test DECIMAL(5,2),
            computer_test DECIMAL(5,2),
            religion_test DECIMAL(5,2)
        );
    """

    conn = create_connection()
    if conn is None:
        return

    try:
        cur = conn.cursor()
        cur.execute(create_table_query)
        conn.commit()
        print("✅ Table created successfully!")
    except Error as e:
        print("❌ Error creating table:", e)
    finally:
        cur.close()
        conn.close()


def upload_csv():
    conn = create_connection()
    if conn is None:
        return

    try:
        cur = conn.cursor()

        with open(csv_path, "r") as f:
            next(f)  # Skip header
            cur.copy_from(
                f,
                "student_performance_dataset",
                sep=","
            )

        conn.commit()
        print("✅ CSV uploaded successfully!")

    except FileNotFoundError:
        print(f"❌ CSV file not found: {csv_path}")
    except Error as e:
        print("❌ Error uploading CSV:", e)
    finally:
        cur.close()
        conn.close()


# ---------------------- RUN FUNCTIONS ----------------------

create_table()
upload_csv()


# -------------------------- CREATE EXAMS TABLE ---------------------------

try:
    conn = psycopg2.connect(
        host="localhost",
        database="studentdb",
        user="postgres",
        password=db_password
    )
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            exam_id  SERIAL PRIMARY KEY,
            student_id INT NOT NULL,
            subjects  VARCHAR(50),
            scores  DECIMAL(5,2),

            CONSTRAINT fk_exams_student
                FOREIGN KEY (student_id)
                REFERENCES student_performance_dataset(student_id)
                ON DELETE CASCADE
        );
    """)

    subjects = {
        "Math": "math_exam",
        "English": "english_exam",
        "Basic_Science": "basic_science_exam",
        "Basic_Tech": "basic_tech_exam",
        "Social_studies": "social_studies_exam",
        "Civic": "civic_exam",
        "business": "business_exam",
        "Agric": "agric_exam",
        "Computer": "computer_exam",
        "Religion": "religion_exam"
    }

    cur.execute(f"""
        SELECT student_id, {", ".join(subjects.values())}
        FROM student_performance_dataset;
    """)

    rows = cur.fetchall()

    reshaped_rows = []
    for row in rows:
        student_id = row[0]
        scores = row[1:]
        for (subject_name, col_name), score in zip(subjects.items(), scores):
            reshaped_rows.append((student_id, subject_name, score))

    if reshaped_rows:
        cur.executemany("""
            INSERT INTO exams (student_id, subjects, scores)
            VALUES (%s, %s, %s)
            ON CONFLICT DO NOTHING;
        """, reshaped_rows)

    conn.commit()
    print("✅ Exams table created and populated successfully!")

except Error as e:
    print("❌ Error in EXAMS section:", e)

finally:
    try:
        cur.close()
        conn.close()
    except:
        pass


# -------------------------- CREATE ASSIGNMENTS TABLE ---------------------------

try:
    conn = psycopg2.connect(
        host="localhost",
        database="studentdb",
        user="postgres",
        password=db_password
    )
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS assignments(
            student_id INT NOT NULL,
            subjects  VARCHAR(50),
            scores  DECIMAL(5,2),

            CONSTRAINT fk_assignments_student
                FOREIGN KEY (student_id)
                REFERENCES student_performance_dataset(student_id)
                ON DELETE CASCADE
        );
    """)

    subjects = {
        "Math": "math_assignment",
        "English": "english_assignment",
        "Basic_Science": "basic_science_assignment",
        "Basic_Tech": "basic_tech_assignment",
        "Social_studies": "social_studies_assignment",
        "Civic": "civic_assignment",
        "business": "business_assignment",
        "Agric": "agric_assignment",
        "Computer": "computer_assignment",
        "Religion": "religion_assignment"
    }

    cur.execute(f"""
        SELECT student_id, {", ".join(subjects.values())}
        FROM student_performance_dataset;
    """)

    rows = cur.fetchall()

    reshaped_rows = []
    for row in rows:
        student_id = row[0]
        scores = row[1:]
        for (subject_name, col_name), score in zip(subjects.items(), scores):
            reshaped_rows.append((student_id, subject_name, score))

    if reshaped_rows:
        cur.executemany("""
            INSERT INTO assignments (student_id, subjects, scores)
            VALUES (%s, %s, %s)
            ON CONFLICT DO NOTHING;
        """, reshaped_rows)

    conn.commit()
    print("✅ Assignments table created and populated successfully!")

except Error as e:
    print("❌ Error in ASSIGNMENTS section:", e)

finally:
    try:
        cur.close()
        conn.close()
    except:
        pass


# -------------------------- CREATE STUDENT SCORES TABLE ---------------------------

def create_student_scores_table():
    conn = None
    cur = None
    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()

        # SQL to create the table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS student_scores (
            student_id INT PRIMARY KEY,
            class VARCHAR(50),
            attendance NUMERIC,

            math_assignment NUMERIC,
            math_test NUMERIC,
            math_exam NUMERIC,

            english_assignment NUMERIC,
            english_test NUMERIC,
            english_exam NUMERIC,

            basic_science_assignment NUMERIC,
            basic_science_test NUMERIC,
            basic_science_exam NUMERIC,

            basic_tech_assignment NUMERIC,
            basic_tech_test NUMERIC,
            basic_tech_exam NUMERIC,

            social_studies_assignment NUMERIC,
            social_studies_test NUMERIC,
            social_studies_exam NUMERIC,

            civic_assignment NUMERIC,
            civic_test NUMERIC,
            civic_exam NUMERIC,

            business_assignment NUMERIC,
            business_test NUMERIC,
            business_exam NUMERIC,

            agric_assignment NUMERIC,
            agric_test NUMERIC,
            agric_exam NUMERIC,

            computer_assignment NUMERIC,
            computer_test NUMERIC,
            computer_exam NUMERIC,

            religion_assignment NUMERIC,
            religion_test NUMERIC,
            religion_exam NUMERIC
        );
        """

        # Execute the SQL
        cur.execute(create_table_query)
        conn.commit()

        print("✅ student_scores table created successfully.")

    except Error as e:
        print("❌ Error creating table:")
        print(e)

    except Exception as e:
        print("❌ Unexpected error:")
        print(e)

    finally:
        try:
            if cur is not None:
                cur.close()
            if conn is not None:
                conn.close()
        except Exception:
            pass


# Run the function
create_student_scores_table()

def populate_student_scores_table():
    """Populate student_scores from student_performance_dataset"""
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()

        # Insert data from student_performance_dataset into student_scores
        cur.execute("""
            INSERT INTO student_scores 
            SELECT 
                student_id,
                class,
                attendance_percentage,
                math_assignment, math_test, math_exam,
                english_assignment, english_test, english_exam,
                basic_science_assignment, basic_science_test, basic_science_exam,
                basic_tech_assignment, basic_tech_test, basic_tech_exam,
                social_studies_assignment, social_studies_test, social_studies_exam,
                civic_assignment, civic_test, civic_exam,
                business_assignment, business_test, business_exam,
                agric_assignment, agric_test, agric_exam,
                computer_assignment, computer_test, computer_exam,
                religion_assignment, religion_test, religion_exam
            FROM student_performance_dataset
            ON CONFLICT (student_id) DO NOTHING;
        """)
        conn.commit()
        print("✅ student_scores table populated successfully!")

    except Exception as e:
        print("❌ Error populating student_scores:", e)

    finally:
        try:
            if cur is not None:
                cur.close()
            if conn is not None:
                conn.close()
        except Exception:
            pass

# Run the population function
populate_student_scores_table()


# -------------------------- CREATE ATTENDANCE TABLE ---------------------------

# -------------------------- CREATE ATTENDANCE TABLE ---------------------------

try:
    conn = psycopg2.connect(
        host="localhost",
        database="studentdb",
        user="postgres",
        password=db_password
    )
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS attendance;")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            student_id INT NOT NULL,
            date DATE NOT NULL,
            present VARCHAR(50) NOT NULL,

            CONSTRAINT fk_attendance_student
                FOREIGN KEY (student_id)
                REFERENCES student_performance_dataset(student_id)
                ON DELETE CASCADE,
            PRIMARY KEY (student_id, date, present)
        );
    """)

    conn.commit()
    print("✅ Attendance table created successfully!")

except Error as e:
    print("❌ Error in ATTENDANCE section:", e)

finally:
    try:
        cur.close()
        conn.close()
    except:
        pass


# -------------------------- CREATE ADDITIONAL TABLES ---------------------------

def create_tables():
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()

        # -----------------------------
        # CREATE CLASSES TABLE
        # -----------------------------
        cur.execute("""
            CREATE TABLE IF NOT EXISTS classes (
                class_id SERIAL PRIMARY KEY,
                class_name VARCHAR(50) UNIQUE NOT NULL
            );
        """)
        conn.commit()

        # Insert classes
        try:
            cur.execute("""
                INSERT INTO classes (class_name)
                SELECT DISTINCT class
                FROM student_scores
                WHERE class IS NOT NULL
                ON CONFLICT (class_name) DO NOTHING;
            """)
            conn.commit()
        except Exception as e:
            print("Error inserting classes:", e)

        # -----------------------------
        # CREATE SUBJECTS TABLE
        # -----------------------------
        cur.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id SERIAL PRIMARY KEY,
                subject_name VARCHAR(50) UNIQUE NOT NULL
            );
        """)
        conn.commit()

        # Create USERS TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(200) NOT NULL,
                role VARCHAR(20) NOT NULL
            );
        """)
        conn.commit()

        print("✅ All additional tables created successfully!")

    except Exception as e:
        print("❌ Could not create tables:", e)

    finally:
        try:
            if cur is not None:
                cur.close()
            if conn is not None:
                conn.close()
        except Exception:
            pass

def extract_subjects_from_columns():
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()

        # Get column names from student_scores
        cur.execute("""
            SELECT column_name 
            FROM information_schema.columns
            WHERE table_name = 'student_scores';
        """)

        columns = [row[0] for row in cur.fetchall()]

        # Filter subject names
        subjects = set()

        for col in columns:
            if col.endswith("_assignment"):
                subjects.add(col.replace("_assignment", ""))
            elif col.endswith("_test"):
                subjects.add(col.replace("_test", ""))
            elif col.endswith("_exam"):
                subjects.add(col.replace("_exam", ""))

        # Insert subjects
        for subject in subjects:
            cur.execute("""
                INSERT INTO subjects (subject_name)
                VALUES (%s)
                ON CONFLICT (subject_name) DO NOTHING;
            """, (subject,))

        conn.commit()
        print("✅ Subjects extracted and inserted:", subjects)

    except Exception as e:
        print("❌ Could not connect to database:", e)

    finally:
        try:
            if cur is not None:
                cur.close()
            if conn is not None:
                conn.close()
        except Exception:
            pass

create_tables()
extract_subjects_from_columns()


# --------------- DATABASE HELPERS ---------------

def connect_db():
    """
    Connect to PostgreSQL database.
    """
    try:
        conn = psycopg2.connect(
            dbname="studentdb",
            user="postgres",
            password=db_password,
            host="localhost",
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        messagebox.showerror("Database Error", f"Unable to connect to database:\n{e}")
        return None


def fetch_all(query, params=None):
    """
    Run a SELECT query and return all rows.
    """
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

    except psycopg2.Error as e:
        if conn:
            conn.close()
        messagebox.showerror("Query Error", f"Database query failed:\n{e}")
        return []


# --------------- SUBJECT MAPPING ---------------

# Map display subject name -> (assignment_col, test_col, exam_col)
SUBJECT_MAP = {
    "Mathematics": ("math_assignment", "math_test", "math_exam"),
    "English": ("english_assignment", "english_test", "english_exam"),
    # You can adjust these based on how you want to treat them
    "Basic Science": ("basic_science_assignment","basic_science_test", "basic_science_exam"),
    "Basic Tech": ("basic_tech_assignment", "basic_tech_test", "basic_tech_exam"),  # or "basic_tec"
    "Social Studies": ("social_studies_assignment", "social_studies_test", "social_studies_exam"),
    "Civic Education": ("civic_assignment", "civic_test", "civic_exam"),
    "Business Studies": ("business_assignment", "business_test", "business_exam"),
    "Agric Science": ("agric_assignment", "agric_test", "agric_exam"),
    "Computer Studies": ("computer_assignment", "computer_test", "computer_exam"),
    "Religion": ("religion_assignment", "religion_test", "religion_exam"),
}

# All columns we want from the table
ALL_COLUMNS = [
    "student_id",
    "class",
    "attendance",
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


# --------------- MAIN APP ---------------

class StudentDashboardFromWideTable:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Dashboard - Using Wide Dataset")
        self.root.geometry("1400x900")
        self.root.bind("<Configure>", self._on_window_resize)

        # Initialize loaded classes data
        self.loaded_classes = {}  # class_name: {'averages': [...], 'subjects': [...]}
        self.resize_timer = None

        title = tk.Label(
            root,
            text="Student Performance Dashboard (All Subjects - Report Card View)",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=10)

        # Controls
        controls = tk.Frame(root)
        controls.pack(fill="x", padx=10, pady=5)

        tk.Label(controls, text="Class:").grid(row=0, column=0, padx=5, sticky="e")
        self.class_var = tk.StringVar()
        self.class_cb = ttk.Combobox(
            controls, textvariable=self.class_var,
            values=self.get_classes(), width=20, state="readonly"
        )
        self.class_cb.grid(row=0, column=1, padx=5)
        self.class_cb.bind("<<ComboboxSelected>>", self.on_class_selected)

        tk.Label(controls, text="Student ID:").grid(row=0, column=2, padx=5, sticky="e")
        self.student_var = tk.StringVar()
        self.student_entry = tk.Entry(
            controls, textvariable=self.student_var, width=25
        )
        self.student_entry.grid(row=0, column=3, padx=5)
        
        # Add placeholder text functionality
        self.student_entry.insert(0, "Enter Student ID...")
        self.student_entry.bind("<FocusIn>", self._on_student_entry_focus_in)
        self.student_entry.bind("<FocusOut>", self._on_student_entry_focus_out)
        self.student_entry.config(fg='grey')

        tk.Button(
            controls, text="Load Report Card",
            command=self.load_report_card
        ).grid(row=0, column=4, padx=10)

        tk.Button(
            controls, text="Show Subject Totals Chart",
            command=self.show_subject_totals_chart
        ).grid(row=0, column=5, padx=10)

        tk.Button(
            controls, text="Pie: Subject Distribution",
            command=self.show_pie_subject_distribution
        ).grid(row=0, column=6, padx=10)

        tk.Button(
            controls, text="Stacked Components",
            command=self.show_stacked_components
        ).grid(row=0, column=7, padx=10)

        tk.Button(
            controls, text="Show Class Performance Overview",
            command=self.show_class_performance_overview
        ).grid(row=0, column=9, padx=10)

        # Report card table
        table_frame = tk.LabelFrame(root, text="Report Card")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("Subject", "Assignment", "Test", "Exam", "Total")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180)
        self.tree.pack(fill="both", expand=True)

        # Chart frame with scrollbar
        self.chart_frame = tk.LabelFrame(root, text="Chart")
        self.chart_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create canvas and scrollbar for chart area
        self.chart_canvas = tk.Canvas(self.chart_frame, bg="white")
        self.chart_scrollbar = tk.Scrollbar(self.chart_frame, orient="vertical", command=self.chart_canvas.yview)
        self.chart_scrollable_frame = tk.Frame(self.chart_canvas, bg="white")
        
        self.chart_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.chart_canvas.configure(scrollregion=self.chart_canvas.bbox("all"))
        )
        
        self.chart_canvas.create_window((0, 0), window=self.chart_scrollable_frame, anchor="nw")
        self.chart_canvas.configure(yscrollcommand=self.chart_scrollbar.set)
        
        self.chart_canvas.pack(side="left", fill="both", expand=True)
        self.chart_scrollbar.pack(side="right", fill="y")
        
        self.inner_frame = tk.Frame(self.chart_scrollable_frame, bg="white")
        self.inner_frame.pack(fill="both", expand=True)
        self.figure = plt.Figure(figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.inner_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Summary label
        self.summary_label = tk.Label(root, text="", anchor="w")
        self.summary_label.pack(fill="x", padx=10, pady=5)

        # Explanation panel
        explain_frame = tk.LabelFrame(root, text="Explanation")
        explain_frame.pack(fill="x", padx=10, pady=5)
        text_frame = tk.Frame(explain_frame)
        text_frame.pack(fill="x", padx=5, pady=5)
        self.explanation_text = tk.Text(text_frame, height=10, wrap="word")
        scrollbar = tk.Scrollbar(text_frame, command=self.explanation_text.yview)
        self.explanation_text.config(yscrollcommand=scrollbar.set)
        self.explanation_text.pack(side=tk.LEFT, fill="x", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # ------------ Load class list ------------
    def get_classes(self):
        try:
            rows = fetch_all("SELECT DISTINCT class FROM student_scores ORDER BY class")
            return [r[0] for r in rows if r[0] is not None]
        except Exception as e:
            messagebox.showerror("Error", f"Unable to load classes:\n{e}")
            return []

    # ------------ Placeholder functionality for student entry ------------
    def _on_student_entry_focus_in(self, event):
        if self.student_entry.get() == "Enter Student ID...":
            self.student_entry.delete(0, "end")
            self.student_entry.config(fg='black')

    def _on_student_entry_focus_out(self, event):
        if self.student_entry.get() == "":
            self.student_entry.insert(0, "Enter Student ID...")
            self.student_entry.config(fg='grey')

    # ------------ On class selected ------------
    def on_class_selected(self, event=None):
        try:
            # Clear the student ID entry when class changes and reset placeholder
            if self.student_entry.get() != "Enter Student ID...":
                self.student_entry.delete(0, "end")
                self.student_entry.insert(0, "Enter Student ID...")
                self.student_entry.config(fg='grey')
        except Exception as e:
            messagebox.showerror("Error", f"Unable to clear student field:\n{e}")

    # ------------ Load report card ------------
    def load_report_card(self):
        try:
            for row in self.tree.get_children():
                self.tree.delete(row)

            class_name = self.class_var.get()
            student_id_str = self.student_var.get()

            # Check for placeholder text
            if student_id_str == "Enter Student ID...":
                student_id_str = ""

            if not (class_name and student_id_str):
                messagebox.showwarning("Input Error", "Please select class and enter student ID.")
                return

            try:
                student_id = int(student_id_str)
            except ValueError:
                messagebox.showwarning("Input Error", "Invalid student_id.")
                return

            # Fetch the row for that student in that class
            query = f"""
                SELECT {", ".join(ALL_COLUMNS)}
                FROM student_scores
                WHERE class = %s AND student_id = %s
            """
            rows = fetch_all(query, (class_name, student_id))

            if not rows:
                messagebox.showinfo("No Data", "No record found for this student.")
                self.summary_label.config(text="")
                return

            row = rows[0]
            col_index = {col: idx for idx, col in enumerate(ALL_COLUMNS)}

            total_overall = 0
            subject_count = 0

            for subj_name, (assi_col, test_col, exam_col) in SUBJECT_MAP.items():
                assignment = self.get_value(row, col_index, assi_col)
                test = self.get_value(row, col_index, test_col)
                exam = self.get_value(row, col_index, exam_col)

                subj_total = assignment + test + exam

                self.tree.insert(
                    "", "end",
                    values=(subj_name, assignment, test, exam, subj_total)
                )

                total_overall += subj_total
                subject_count += 1

            attendance = self.get_value(row, col_index, "attendance")

            if subject_count > 0:
                avg_per_subject = total_overall / subject_count
                self.summary_label.config(
                    text=f"Student ID: {student_id} | Class: {class_name} | "
                         f"Attendance: {attendance:.1f}% | "
                         f"Total: {total_overall:.1f} | Avg per Subject: {avg_per_subject:.1f}"
                )
            else:
                self.summary_label.config(
                    text=f"No subjects mapped for this student."
                )

            # Clear explanation text when loading new student
            self.explanation_text.delete("1.0", "end")

        except Exception as e:
            messagebox.showerror("Load Error", f"Unable to load report card:\n{e}")

    def get_value(self, row, col_index, col_name):
        if col_name is None:
            return 0.0
        if col_name not in col_index:
            return 0.0
        val = row[col_index[col_name]]
        if val is None:
            return 0.0
        try:
            return float(val)
        except (TypeError, ValueError):
            return 0.0

    # ------------ Helpers to read treeview data ------------
    def _get_tree_scores(self):
        items = self.tree.get_children()
        if not items:
            return None
        subjects, assignments, tests, exams, totals = [], [], [], [], []
        for it in items:
            vals = self.tree.item(it)["values"]
            try:
                subj = str(vals[0])
                a = float(vals[1])
                t = float(vals[2])
                e = float(vals[3])
                tot = float(vals[4])
            except Exception:
                # fallback safe conversion
                subj = str(vals[0])
                a = float(vals[1]) if vals[1] else 0.0
                t = float(vals[2]) if vals[2] else 0.0
                e = float(vals[3]) if vals[3] else 0.0
                tot = a + t + e
            subjects.append(subj)
            assignments.append(a)
            tests.append(t)
            exams.append(e)
            totals.append(tot)
        return subjects, assignments, tests, exams, totals

    # ------------ Chart: subject totals ------------
    def show_subject_totals_chart(self):
        try:
            data = self._get_tree_scores()
            if not data:
                messagebox.showinfo("Info", "No data in report card. Load a student first.")
                return

            subjects, _, _, _, totals = data

            self.figure.clear()
            ax = self.figure.add_subplot(111)
            bars = ax.bar(range(len(subjects)), totals, color="teal")
            ax.set_xticks(range(len(subjects)))
            ax.set_xticklabels(subjects, rotation=45, ha="right")
            ax.set_title("Total Score per Subject")
            ax.set_xlabel("Subject")
            ax.set_ylabel("Total (Assignment + Test + Exam)")
            # Add score labels on bars
            max_height = max(totals) if totals else 0
            ax.set_ylim(0, max_height + 10)  # Add padding for labels
            for bar, score in zip(bars, totals):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f'{score:.1f}', ha='center', va='bottom')
            self.figure.tight_layout()
            self.canvas.draw()

            # brief explanation
            total_sum = sum(totals) or 1.0
            avg_total = total_sum / len(totals) if totals else 0
            max_total = max(totals) if totals else 0
            min_total = min(totals) if totals else 0
            lines = [f"Overall total across subjects: {total_sum:.1f}", f"Average total per subject: {avg_total:.1f}", f"Highest subject total: {max_total:.1f}", f"Lowest subject total: {min_total:.1f}", ""]
            for subj, val in zip(subjects, totals):
                pct = (val / total_sum) * 100
                contribution = "High" if pct > 20 else "Medium" if pct > 10 else "Low"
                lines.append(f"{subj}: {val:.1f} ({pct:.1f}%) — {contribution} contribution")
            self.explanation_text.delete("1.0", "end")
            self.explanation_text.insert("end", "\n".join(lines))

        except Exception as e:
            messagebox.showerror("Chart Error", f"Unable to generate chart:\n{e}")

    # ------------ Pie chart ------------
    def show_pie_subject_distribution(self):
        data = self._get_tree_scores()
        if not data:
            messagebox.showinfo("Info", "No data in report card. Load a student first.")
            return
        subjects, _, _, _, totals = data
        total_sum = sum(totals) or 1.0
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.pie(totals, labels=subjects, autopct="%1.1f%%", startangle=90)
        ax.set_title("Subject contribution to total score")
        self.figure.tight_layout()
        self.canvas.draw()

        lines = []
        for subj, val in zip(subjects, totals):
            pct = (val / total_sum) * 100
            if pct >= 12:
                level = "High"
            elif pct >= 6:
                level = "Medium"
            else:
                level = "Low"
            lines.append(f"{subj}: {val:.1f} ({pct:.1f}%) — {level} contribution")
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("end", "\n".join(lines))

    # ------------ Stacked bar (assignment/test/exam) ------------
    def show_stacked_components(self):
        data = self._get_tree_scores()
        if not data:
            messagebox.showinfo("Info", "No data in report card. Load a student first.")
            return
        subjects, ass, tests, exams, totals = data
        ind = list(range(len(subjects)))
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.bar(ind, ass, label="Assignment")
        ax.bar(ind, tests, bottom=ass, label="Test")
        bottom = [a + t for a, t in zip(ass, tests)]
        ax.bar(ind, exams, bottom=bottom, label="Exam")
        ax.set_xticks(ind)
        ax.set_xticklabels(subjects, rotation=45, ha="right")
        ax.legend()
        ax.set_title("Component contributions per subject")
        self.figure.tight_layout()
        self.canvas.draw()

        lines = []
        for subj, a, t, e, tot in zip(subjects, ass, tests, exams, totals):
            if tot == 0:
                lines.append(f"{subj}: no score")
            else:
                lines.append(f"{subj}: Assign {a/tot*100:.1f}%, Test {t/tot*100:.1f}%, Exam {e/tot*100:.1f}%")
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("end", "\n".join(lines))

    # ------------ Histogram of totals ------------
    def show_totals_histogram(self):
        data = self._get_tree_scores()
        if not data:
            messagebox.showinfo("Info", "No data in report card. Load a student first.")
            return
        _, _, _, _, totals = data
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.hist(totals, bins=min(8, max(1, len(totals))), color="teal", edgecolor="black")
        ax.set_title("Histogram of Subject Totals")
        ax.set_xlabel("Total score")
        ax.set_ylabel("Frequency")
        self.figure.tight_layout()
        self.canvas.draw()

        mean = statistics.mean(totals) if totals else 0
        median = statistics.median(totals) if totals else 0
        stdev = statistics.pstdev(totals) if len(totals) > 1 else 0.0
        lines = [
            f"Subjects: {len(totals)}",
            f"Mean total: {mean:.1f}",
            f"Median total: {median:.1f}",
            f"Std dev: {stdev:.2f}",
            "",
            "Interpretation:",
            "- Mean vs median: if mean >> median, high scores skew distribution.",
            "- Std dev: higher value → more variability between subject totals.",
        ]
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("end", "\n".join(lines))


    # ------------ Class Performance Overview ------------
    def show_class_performance_overview(self):
        try:
            class_name = self.class_var.get()
            if not class_name:
                messagebox.showwarning("Input Error", "Please select a class first.")
                return

            if class_name in self.loaded_classes:
                messagebox.showinfo("Info", f"Class {class_name} is already loaded.")
                return

            # Fetch all students in the class
            query = f"""
                SELECT {", ".join(ALL_COLUMNS)}
                FROM student_scores
                WHERE class = %s
            """
            rows = fetch_all(query, (class_name,))

            if not rows:
                messagebox.showinfo("No Data", f"No data found for class {class_name}.")
                return

            # Compute class averages for each subject
            subject_averages = {}
            attendance_list = []
            student_count = len(rows)

            for row in rows:
                col_index = {col: idx for idx, col in enumerate(ALL_COLUMNS)}
                attendance = self.get_value(row, col_index, "attendance")
                if attendance is not None:
                    attendance_list.append(attendance)

                for subj_name, (assi_col, test_col, exam_col) in SUBJECT_MAP.items():
                    assignment = self.get_value(row, col_index, assi_col)
                    test = self.get_value(row, col_index, test_col)
                    exam = self.get_value(row, col_index, exam_col)
                    total = assignment + test + exam
                    if subj_name not in subject_averages:
                        subject_averages[subj_name] = []
                    subject_averages[subj_name].append(total)

            # Calculate averages
            avg_scores = {subj: sum(scores)/len(scores) for subj, scores in subject_averages.items()}
            subjects = list(avg_scores.keys())
            averages = list(avg_scores.values())

            # Store the data
            self.loaded_classes[class_name] = {'averages': averages, 'subjects': subjects, 'student_count': student_count, 'avg_attendance': sum(attendance_list)/len(attendance_list) if attendance_list else 0}

            # Replot all loaded classes
            self._plot_class_charts()

            # Detailed explanation for all loaded classes
            self._update_class_explanations()

        except Exception as e:
            messagebox.showerror("Error", f"Unable to generate class overview:\n{e}")

    def _plot_class_charts(self):
        if not self.loaded_classes:
            return

        num_classes = len(self.loaded_classes)
        self.figure.clear()
        
        # Get frame size and set figure size accordingly
        self.root.update_idletasks()
        frame_width = self.inner_frame.winfo_width()
        frame_height = self.inner_frame.winfo_height()
        dpi = self.figure.get_dpi()
        if frame_width > 1 and frame_height > 1:
            fig_width = frame_width / dpi
            fig_height = frame_height / dpi
            self.figure.set_size_inches(fig_width, fig_height)
        else:
            fig_width = 14
            fig_height = 8 * num_classes  # Increased height for better label visibility
            self.figure.set_size_inches(fig_width, fig_height)
        
        self.figure.subplots_adjust(hspace=0.5, bottom=0.3)  # Increased bottom space for rotated x-labels
        
        if num_classes == 1:
            ax = self.figure.add_subplot(111)
            class_name = list(self.loaded_classes.keys())[0]
            data = self.loaded_classes[class_name]
            subjects = data['subjects']
            averages = data['averages']
            bars = ax.bar(range(len(subjects)), averages, color="skyblue")
            ax.set_xticks(range(len(subjects)))
            ax.set_xticklabels(subjects, rotation=45, ha="right", fontsize=8)
            ax.set_title(f"Class Average Scores - {class_name}")
            ax.set_xlabel("Subject")
            ax.set_ylabel("Average Total Score")
            max_height = max(averages) if averages else 0
            ax.set_ylim(0, max_height + 10)
            for bar, avg in zip(bars, averages):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f'{avg:.1f}', ha='center', va='bottom', fontsize=8)
        else:
            # Multiple classes, use subplots
            for i, (class_name, data) in enumerate(self.loaded_classes.items()):
                ax = self.figure.add_subplot(num_classes, 1, i+1)
                subjects = data['subjects']
                averages = data['averages']
                bars = ax.bar(range(len(subjects)), averages, color="skyblue")
                ax.set_xticks(range(len(subjects)))
                ax.set_xticklabels(subjects, rotation=45, ha="right", fontsize=8)
                ax.set_title(f"Class Average Scores - {class_name}")
                ax.set_xlabel("Subject")
                ax.set_ylabel("Average Total Score")
                max_height = max(averages) if averages else 0
                ax.set_ylim(0, max_height + 10)
                for bar, avg in zip(bars, averages):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f'{avg:.1f}', ha='center', va='bottom', fontsize=8)
        # Remove tight_layout as it can override our custom spacing
        # self.figure.tight_layout()
        self.canvas.draw()
        # Update scroll region after drawing
        self.chart_canvas.configure(scrollregion=self.chart_canvas.bbox("all"))

    def _on_window_resize(self, event):
        if hasattr(self, 'loaded_classes') and self.loaded_classes:
            if self.resize_timer is not None:
                self.root.after_cancel(self.resize_timer)
            self.resize_timer = self.root.after(200, self._plot_class_charts)

    def _update_class_explanations(self):
        lines = []
        for class_name, data in self.loaded_classes.items():
            averages = data['averages']
            subjects = data['subjects']
            student_count = data['student_count']
            avg_attendance = data['avg_attendance']
            overall_avg = sum(averages) / len(averages) if averages else 0
            highest_avg = max(averages) if averages else 0
            lowest_avg = min(averages) if averages else 0
            best_subject = subjects[averages.index(highest_avg)] if averages else "N/A"
            worst_subject = subjects[averages.index(lowest_avg)] if averages else "N/A"
            # Calculate additional stats
            import statistics
            mean_score = statistics.mean(averages) if averages else 0
            median_score = statistics.median(averages) if averages else 0
            stdev_score = statistics.stdev(averages) if len(averages) > 1 else 0
            lines.append(f"=== Class Performance Overview: {class_name} ===")
            lines.append(f"• Total Students: {student_count}")
            lines.append(f"• Average Attendance: {avg_attendance:.1f}%")
            lines.append(f"• Overall Average Score: {overall_avg:.1f}")
            lines.append(f"• Mean Subject Score: {mean_score:.1f}")
            lines.append(f"• Median Subject Score: {median_score:.1f}")
            lines.append(f"• Score Variability (Std Dev): {stdev_score:.2f}")
            lines.append(f"• Highest Performing Subject: {best_subject} ({highest_avg:.1f})")
            lines.append(f"• Lowest Performing Subject: {worst_subject} ({lowest_avg:.1f})")
            lines.append("")
            lines.append("Detailed Subject Analysis:")
            avg_scores = dict(zip(subjects, averages))
            for subj, avg in avg_scores.items():
                pct = (avg / sum(averages)) * 100 if sum(averages) > 0 else 0
                performance = "Excellent (80+)" if avg > 80 else "Good (60-80)" if avg > 60 else "Needs Improvement (<60)"
                trend = "Above Class Average" if avg > overall_avg else "Below Class Average" if avg < overall_avg else "At Class Average"
                contribution = "Major" if pct > 15 else "Moderate" if pct > 10 else "Minor"
                lines.append(f"  - {subj}: {avg:.1f} ({pct:.1f}% contribution) — {performance} — {trend} — {contribution} impact")
            lines.append("")
            lines.append("Recommendations and Insights:")
            if avg_attendance < 70:
                lines.append("  - Attendance is low; consider engagement strategies to improve participation.")
            if stdev_score > 15:
                lines.append("  - High score variability indicates inconsistent performance; review teaching methods.")
            if lowest_avg < 50:
                lines.append(f"  - Prioritize improvement in {worst_subject} with targeted interventions.")
            if highest_avg > 90:
                lines.append(f"  - Leverage strengths in {best_subject} to boost overall performance.")
            if overall_avg > 75:
                lines.append("  - Strong overall performance; focus on maintaining and advancing excellence.")
            else:
                lines.append("  - Room for improvement; implement comprehensive support programs.")
            lines.append("")
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("end", "\n".join(lines))


# --------------- RUN APP ---------------

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentDashboardFromWideTable(root)
    root.mainloop()