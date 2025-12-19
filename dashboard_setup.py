import tkinter as tk
from tkinter import ttk, messagebox, Canvas, Scrollbar
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend to avoid threading issues
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import os
from student_dashboard import fetch_all

# Import your existing dashboard class
from Student_performance_dashboard import StudentDashboardFromWideTable


class VisualizationViewer:
    """Display generated visualizations with descriptions in a Toplevel window."""
    def __init__(self, parent, visualizations):
        self.parent = parent
        self.visualizations = visualizations  # list of (fig, title, desc) tuples
        self.window = tk.Toplevel(parent)
        self.window.title("Data Visualizations")
        self.window.geometry("1400x900")
        self.setup_ui()

    def setup_ui(self):
        """Create scrollable gallery of visualizations."""
        print(f"DEBUG: VisualizationViewer.setup_ui() called with {len(self.visualizations)} visualizations")
        
        # Header
        header = tk.Frame(self.window, bg="#2c3e50", height=50)
        header.pack(fill="x")
        tk.Label(
            header,
            text=f"📊 Data Visualizations Gallery ({len(self.visualizations)} charts)",
            font=("Arial", 14, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(side="left", padx=20, pady=10)

        # Scrollable frame for visualizations
        container = tk.Frame(self.window)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        canvas = Canvas(container, bg="white", highlightthickness=0)
        scrollbar = Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add each visualization as a card
        for idx, (fig, title, description) in enumerate(self.visualizations):
            self.create_viz_card(scrollable_frame, idx, fig, title, description)

    def create_viz_card(self, parent, idx, fig, title, description):
        """Create a single visualization card with thumbnail and description."""
        card = tk.LabelFrame(parent, text=f"{idx + 1}. {title}", font=("Arial", 11, "bold"), bg="#f8f9fa")
        card.pack(fill="x", padx=5, pady=10)

        # Description
        desc_label = tk.Label(
            card,
            text=description,
            font=("Arial", 9),
            fg="#555",
            wraplength=900,
            justify="left",
            bg="#f8f9fa"
        )
        desc_label.pack(anchor="w", padx=10, pady=5)

        # Canvas for matplotlib figure (thumbnail size)
        try:
            fig.set_size_inches(10, 4.5)
            fig_canvas = FigureCanvasTkAgg(fig, master=card)
            fig_canvas.draw()
            fig_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
            print(f"DEBUG: Successfully embedded figure {idx + 1}: {title}")
        except Exception as e:
            # Fallback: show error label if figure embedding fails
            error_label = tk.Label(
                card,
                text=f"Could not display chart: {str(e)}",
                font=("Arial", 9),
                fg="red",
                bg="#f8f9fa"
            )
            error_label.pack(padx=10, pady=5)
            print(f"DEBUG: Error embedding figure {idx + 1}: {e}")

        # Expand button
        expand_btn = tk.Button(
            card,
            text="View Full Size",
            command=lambda: self.show_full_visualization(fig, title),
            bg="#3498db",
            fg="white",
            font=("Arial", 9)
        )
        expand_btn.pack(pady=5)

    def show_full_visualization(self, fig, title):
        """Display full-size visualization in a new window."""
        full_window = tk.Toplevel(self.window)
        full_window.title(title)
        full_window.geometry("1400x900")

        canvas = FigureCanvasTkAgg(fig, master=full_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


class EnterScoresWindow:
    """Window for teachers to enter new scores for students."""
    def __init__(self, master):
        self.win = master
        self.win.title("Enter Scores")
        self.win.geometry("900x600")
        self.build()

    def build(self):
        frm = tk.Frame(self.win, padx=10, pady=10)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text="Student ID:").grid(row=0, column=0, sticky="e")
        self.student_id_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.student_id_var).grid(row=0, column=1, sticky="w")

        tk.Label(frm, text="Subject (e.g. math):").grid(row=1, column=0, sticky="e")
        self.subject_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.subject_var).grid(row=1, column=1, sticky="w")

        tk.Label(frm, text="Category (assignment/test/exam):").grid(row=2, column=0, sticky="e")
        self.category_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.category_var).grid(row=2, column=1, sticky="w")

        tk.Label(frm, text="Score (0-100):").grid(row=3, column=0, sticky="e")
        self.score_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.score_var).grid(row=3, column=1, sticky="w")

        tk.Button(frm, text="Save Score", bg="#27ae60", fg="white", command=self.save_score).grid(row=4, column=0, columnspan=2, pady=10)

        self.status_label = tk.Label(frm, text="", fg="green")
        self.status_label.grid(row=5, column=0, columnspan=2)

    def save_score(self):
        import psycopg2
        from config import db_password
        try:
            sid = int(self.student_id_var.get())
            subject = self.subject_var.get().strip().lower()
            category = self.category_var.get().strip().lower()
            score = float(self.score_var.get())
            if not (0 <= score <= 100):
                raise ValueError("Score must be between 0 and 100")

            column = f"{subject}_{category}"
            conn = psycopg2.connect(dbname="studentdb", user="postgres", password=db_password, host="localhost", port="5432")
            cur = conn.cursor()
            cur.execute(f"UPDATE student_performance_dataset SET {column} = %s WHERE student_id = %s", (score, sid))
            if cur.rowcount == 0:
                cols = "student_id, class, " + column
                cur.execute(f"INSERT INTO student_performance_dataset ({cols}) VALUES (%s, %s, %s)", (sid, 'Unknown', score))
            conn.commit()
            cur.close()
            conn.close()
            self.status_label.config(text="Saved successfully", fg="green")
        except Exception as e:
            self.status_label.config(text=str(e), fg="red")


class ClassPerformanceWindow:
    """Window to show class-level statistics."""
    def __init__(self, master):
        self.win = master
        self.win.title("Class Performance")
        self.win.geometry("1000x700")
        self.build()

    def build(self):
        frm = tk.Frame(self.win, padx=10, pady=10)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text="Class Name:").grid(row=0, column=0, sticky="e")
        self.class_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.class_var).grid(row=0, column=1, sticky="w")
        tk.Button(frm, text="Load", command=self.load_stats).grid(row=0, column=2, padx=10)

        self.canvas_frame = tk.Frame(frm)
        self.canvas_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=10)

    def load_stats(self):
        import pandas as pd
        try:
            cls = self.class_var.get().strip()
            df = pd.read_csv('student_performance_dataset.csv')
            sub_df = df[df['class'].astype(str).str.lower() == cls.lower()]
            if sub_df.empty:
                messagebox.showinfo('Info', 'No data for class')
                return
            means = sub_df.select_dtypes(include=[float, int]).mean()
            fig, ax = plt.subplots(figsize=(10, 4))
            means.plot(kind='bar', ax=ax)
            ax.set_title(f'Average Scores - Class {cls}')
            ax.set_ylabel('Average')
            fig_canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
            fig_canvas.draw()
            fig_canvas.get_tk_widget().pack(fill='both', expand=True)
        except Exception as e:
            messagebox.showerror('Error', str(e))


class AttendanceRecordsWindow:
    """Window to record and view attendance."""
    def __init__(self, master):
        self.win = master
        self.win.title("Attendance Records")
        self.win.geometry("900x600")
        self.build()

    def build(self):
        frm = tk.Frame(self.win, padx=10, pady=10)
        frm.pack(fill='both', expand=True)

        tk.Label(frm, text='Student ID:').grid(row=0, column=0, sticky='e')
        self.sid_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.sid_var).grid(row=0, column=1, sticky='w')

        tk.Label(frm, text='Date (YYYY-MM-DD):').grid(row=1, column=0, sticky='e')
        self.date_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.date_var).grid(row=1, column=1, sticky='w')

        tk.Label(frm, text='Present (yes/no):').grid(row=2, column=0, sticky='e')
        self.present_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.present_var).grid(row=2, column=1, sticky='w')

        tk.Button(frm, text='Save Attendance', bg='#27ae60', fg='white', command=self.save_attendance).grid(row=3, column=0, columnspan=2, pady=10)

    def save_attendance(self):
        import psycopg2
        from config import db_password
        try:
            sid = int(self.sid_var.get())
            date = self.date_var.get().strip()
            present = 1 if self.present_var.get().strip().lower() in ('yes', 'y', '1', 'true') else 0
            conn = psycopg2.connect(dbname='studentdb', user='postgres', password=db_password, host='localhost', port='5432')
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS attendance (student_id INT, date DATE, present INT)")
            cur.execute("INSERT INTO attendance (student_id, date, present) VALUES (%s, %s, %s)", (sid, date, present))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo('Saved', 'Attendance recorded')
        except Exception as e:
            messagebox.showerror('Error', str(e))


class UpdateGradesWindow:
    """Window to update existing grades with audit feedback."""
    def __init__(self, master):
        self.win = master
        self.win.title('Update Grades')
        self.win.geometry('900x600')
        self.build()

    def build(self):
        frm = tk.Frame(self.win, padx=10, pady=10)
        frm.pack(fill='both', expand=True)

        tk.Label(frm, text='Student ID:').grid(row=0, column=0, sticky='e')
        self.sid_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.sid_var).grid(row=0, column=1, sticky='w')

        tk.Label(frm, text='Column (e.g. math_exam):').grid(row=1, column=0, sticky='e')
        self.col_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.col_var).grid(row=1, column=1, sticky='w')

        tk.Label(frm, text='New Score:').grid(row=2, column=0, sticky='e')
        self.new_score_var = tk.StringVar()
        tk.Entry(frm, textvariable=self.new_score_var).grid(row=2, column=1, sticky='w')

        tk.Button(frm, text='Update', bg='#f39c12', fg='white', command=self.update_grade).grid(row=3, column=0, columnspan=2, pady=10)

    def update_grade(self):
        import psycopg2
        from config import db_password
        try:
            sid = int(self.sid_var.get())
            col = self.col_var.get().strip()
            score = float(self.new_score_var.get())
            conn = psycopg2.connect(dbname='studentdb', user='postgres', password=db_password, host='localhost', port='5432')
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS grade_audit (student_id INT, column_name VARCHAR, old_value DECIMAL, new_value DECIMAL, changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            cur.execute(f"SELECT {col} FROM student_performance_dataset WHERE student_id = %s", (sid,))
            old = cur.fetchone()
            old_val = old[0] if old else None
            cur.execute(f"UPDATE student_performance_dataset SET {col} = %s WHERE student_id = %s", (score, sid))
            cur.execute("INSERT INTO grade_audit (student_id, column_name, old_value, new_value) VALUES (%s, %s, %s, %s)", (sid, col, old_val, score))
            conn.commit()
            cur.close()
            conn.close()
            messagebox.showinfo('Updated', 'Grade updated and audited')
        except Exception as e:
            messagebox.showerror('Error', str(e))


class Dashboard:
    def __init__(self, root, auth, parent_root):
        self.root = root
        self.auth = auth
        self.parent_root = parent_root
        self.setup_ui()
    
    def setup_ui(self):
        """Create dashboard UI based on user role"""
        self.root.title(f"Dashboard - {self.auth.username} ({self.auth.role.upper()})")
        # Create role-based menu bar
        self.create_menu_bar()
        self.root.geometry("1400x850")
        
        # Header
        header = tk.Frame(self.root, bg="#2c3e50")
        header.pack(fill="x")
        
        tk.Label(
            header,
            text=f"Welcome {self.auth.username.upper()}! | Role: {self.auth.role.upper()}",
            font=("Arial", 14, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(side="left", padx=20, pady=10)
        
        tk.Button(
            header,
            text="Logout",
            command=self.logout,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10)
        ).pack(side="right", padx=20, pady=10)
        
        # Content area with scrollbar
        content_container = tk.Frame(self.root)
        content_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Create canvas and scrollbar for scrollable content
        canvas = Canvas(content_container, bg="white", highlightthickness=0)
        scrollbar = Scrollbar(content_container, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg="white")

        content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Enable mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Load appropriate view
        if self.auth.role == "admin":
            self.admin_view(content)
        elif self.auth.role == "teacher":
            self.teacher_view(content)
        elif self.auth.role == "student":
            self.student_view(content)

    def create_menu_bar(self):
        """Create a role-based menu bar depending on user role"""
        role = self.auth.role  # admin, teacher, student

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
            admin_menu.add_command(label="Data Visualizations", command=self.open_data_visualizations)
            admin_menu.add_command(label="View All Classes")
            admin_menu.add_command(label="System Settings")
            menubar.add_cascade(label="Admin Panel", menu=admin_menu)

        # ------------------ TEACHER MENU ------------------
        if role == "teacher":
            teacher_menu = tk.Menu(menubar, tearoff=0)
            teacher_menu.add_command(label="Enter Scores", command=self.open_enter_scores)
            teacher_menu.add_command(label="Data Visualizations", command=self.open_data_visualizations)
            teacher_menu.add_command(label="Class Performance", command=self.open_class_performance)
            teacher_menu.add_command(label="Attendance Records", command=self.open_attendance_records)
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
    
    def admin_view(self, parent):
        """Admin dashboard"""
        tk.Label(parent, text="👨‍💼 ADMIN DASHBOARD", font=("Arial", 14, "bold")).pack(pady=10)
        
        button_frame = tk.Frame(parent)
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="View All Students",
            command=lambda: self.view_students(),
            bg="#3498db",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="View All Teachers",
            command=lambda: self.view_teachers(),
            bg="#3498db",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="Manage Users",
            command=lambda: messagebox.showinfo("Info", "User management coming soon!"),
            bg="#9b59b6",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
    
    def teacher_view(self, parent):
        """Teacher dashboard"""
        tk.Label(parent, text="👨‍🏫 TEACHER DASHBOARD", font=("Arial", 14, "bold")).pack(pady=10)
        
        button_frame = tk.Frame(parent)
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Enter Scores",
            command=lambda: self.open_enter_scores(),
            bg="#27ae60",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="Class Performance",
            command=lambda: self.open_class_performance(),
            bg="#2980b9",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="Attendance Records",
            command=lambda: self.open_attendance_records(),
            bg="#8e44ad",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="Update Grades",
            command=lambda: self.open_update_grades(),
            bg="#f39c12",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
        
        tk.Button(
            button_frame,
            text="View Student Performance",
            command=lambda: self.open_student_dashboard(),
            bg="#e74c3c",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
    
    def student_view(self, parent):
        """Student dashboard"""
        tk.Label(parent, text="👨‍🎓 STUDENT DASHBOARD", font=("Arial", 14, "bold")).pack(pady=10)
        
        button_frame = tk.Frame(parent)
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="View My Report Card",
            command=lambda: self.open_student_dashboard(),
            bg="#e74c3c",
            fg="white",
            width=25,
            font=("Arial", 10)
        ).pack(pady=5)
    
    def view_students(self):
        """View all students"""
        try:
            rows = fetch_all("SELECT student_id, class FROM student_scores LIMIT 20")
            if rows:
                messagebox.showinfo("Students", f"Total students found: {len(rows)}\n\nFirst few students:\n{chr(10).join([f'ID: {r[0]}, Class: {r[1]}' for r in rows[:5]])}")
            else:
                messagebox.showinfo("Students", "No students found")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def view_teachers(self):
        """View all teachers"""
        try:
            rows = fetch_all("SELECT username FROM users WHERE role = 'teacher'")
            if rows:
                messagebox.showinfo("Teachers", f"Teachers: {', '.join([r[0] for r in rows])}")
            else:
                messagebox.showinfo("Teachers", "No teachers found")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def open_student_dashboard(self):
        """Open student performance dashboard"""
        StudentDashboardFromWideTable(tk.Toplevel(self.root))

    def open_data_visualizations(self):
        """Run data visualization generation in a background thread and display in VisualizationViewer."""
        def _run():
            try:
                # import inside thread to avoid blocking main import
                from Data_visualization import generate_visualizations
                visualizations = generate_visualizations()
                # show viewer in main thread
                self.root.after(0, lambda: VisualizationViewer(self.root, visualizations))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Visualization Error", str(e)))

        # Show progress dialog
        messagebox.showinfo("Generating Visualizations", "Building charts... This may take a moment.")
        threading.Thread(target=_run, daemon=True).start()

    def open_enter_scores(self):
        """Open Enter Scores window"""
        EnterScoresWindow(tk.Toplevel(self.root))

    def open_class_performance(self):
        """Open Class Performance window"""
        ClassPerformanceWindow(tk.Toplevel(self.root))

    def open_attendance_records(self):
        """Open Attendance Records window"""
        AttendanceRecordsWindow(tk.Toplevel(self.root))

    def open_update_grades(self):
        """Open Update Grades window"""
        UpdateGradesWindow(tk.Toplevel(self.root))
    
    def logout(self):
        """Handle logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            self.parent_root.deiconify()