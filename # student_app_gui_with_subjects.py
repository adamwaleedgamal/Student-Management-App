# student_app_gui_full_ui.py
import tkinter as tk
from tkinter import messagebox
import json
import os

USERS_FILE = "users.json"
STUDENTS_FILE = "students.json"

# ---------- Helper Functions ----------
def safe_load_json(path, default):
    try:
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=4)
            return default
        with open(path, "r", encoding="utf-8") as f:
            text = f.read().strip()
            if not text:
                return default
            return json.loads(text)
    except (json.JSONDecodeError, OSError):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=4)
        return default

def safe_save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ---------- Initialize Users and Students ----------
default_user = {"username": "admin", "password": "admin123", "role": "admin"}
users = safe_load_json(USERS_FILE, [default_user])
if not any(u.get("username") == "admin" for u in users):
    users.append(default_user)
    safe_save_json(USERS_FILE, users)

if not os.path.exists(STUDENTS_FILE):
    safe_save_json(STUDENTS_FILE, [])

def load_students():
    students = safe_load_json(STUDENTS_FILE, [])
    for s in students:
        if "subjects" not in s:
            s["subjects"] = {"Cyber Security":0, "Python":0, "IT":0, "Math":0, "English":0}
    return students

def save_students(data):
    safe_save_json(STUDENTS_FILE, data)

# ---------- Student Window ----------
def open_student_window(root, role, username=None):
    root.withdraw()
    win = tk.Toplevel()
    win.title("Student Management System")
    win.geometry("750x800")
    win.config(bg="#f0f0f0")

    # ---------- Admin Dashboard ----------
    if role == "admin":
        # ----- Add Student -----
        frm_add = tk.LabelFrame(win, text="Add Student", padx=10, pady=10, bg="#f0f0f0")
        frm_add.pack(fill="x", padx=15, pady=10)

        tk.Label(frm_add, text="Name:", bg="#f0f0f0").grid(row=0, column=0, sticky="w")
        entry_name = tk.Entry(frm_add, width=30)
        entry_name.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(frm_add, text="Age:", bg="#f0f0f0").grid(row=1, column=0, sticky="w")
        entry_age = tk.Entry(frm_add, width=10)
        entry_age.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(frm_add, text="Class:", bg="#f0f0f0").grid(row=2, column=0, sticky="w")
        entry_grade = tk.Entry(frm_add, width=20)
        entry_grade.grid(row=2, column=1, padx=5, pady=2)

        tk.Label(frm_add, text="Username:", bg="#f0f0f0").grid(row=3, column=0, sticky="w")
        entry_user = tk.Entry(frm_add, width=20)
        entry_user.grid(row=3, column=1, padx=5, pady=2)

        tk.Label(frm_add, text="Password:", bg="#f0f0f0").grid(row=4, column=0, sticky="w")
        entry_pass = tk.Entry(frm_add, width=20)
        entry_pass.grid(row=4, column=1, padx=5, pady=2)

        def add_student():
            name = entry_name.get().strip()
            age_text = entry_age.get().strip()
            grade = entry_grade.get().strip()
            uname = entry_user.get().strip()
            upass = entry_pass.get().strip()

            if not name or not age_text or not grade or not uname or not upass:
                messagebox.showerror("Error", "All fields are required.")
                return
            try:
                age = int(age_text)
            except:
                messagebox.showerror("Error", "Age must be numeric.")
                return

            # Add to students
            students = load_students()
            next_id = max([s.get("id", 0) for s in students], default=0) + 1
            subjects = {"Cyber Security":0, "Python":0, "IT":0, "Math":0, "English":0}

            students.append({
                "id": next_id,
                "name": name,
                "age": age,
                "grade": grade,
                "subjects": subjects
            })
            save_students(students)

            # Add to users
            users = safe_load_json(USERS_FILE, [default_user])
            if any(u["username"] == uname for u in users):
                messagebox.showerror("Error", "Username already exists.")
                return
            users.append({"username": uname, "password": upass, "role": "student", "student_id": next_id})
            safe_save_json(USERS_FILE, users)

            messagebox.showinfo("Success", "Student added.")
            entry_name.delete(0, tk.END)
            entry_age.delete(0, tk.END)
            entry_grade.delete(0, tk.END)
            entry_user.delete(0, tk.END)
            entry_pass.delete(0, tk.END)
            refresh_list()

        tk.Button(frm_add, text="Add Student", bg="#4a90e2", fg="white", command=add_student).grid(row=5, columnspan=2, pady=8)

        # ----- Students List -----
        frm_list = tk.LabelFrame(win, text="Students List", padx=10, pady=10, bg="#f0f0f0")
        frm_list.pack(fill="both", expand=True, padx=15, pady=10)

        listbox = tk.Listbox(frm_list, font=("Arial", 12))
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(frm_list, command=listbox.yview)
        scrollbar.pack(side="right", fill="y")
        listbox.config(yscrollcommand=scrollbar.set)

        def refresh_list():
            listbox.delete(0, tk.END)
            students = load_students()
            if not students:
                listbox.insert(tk.END, "No students available.")
                return
            for s in students:
                listbox.insert(tk.END, f"ID: {s['id']} | {s['name']} | Age: {s['age']} | Class: {s['grade']}")

        tk.Button(win, text="Refresh List", bg="#4a90e2", fg="white", command=refresh_list).pack(pady=5)
        refresh_list()

        # ----- Search & Edit by ID -----
        frm_search = tk.LabelFrame(win, text="Search & Edit Student by ID", padx=10, pady=10, bg="#f0f0f0")
        frm_search.pack(fill="x", padx=15, pady=10)

        tk.Label(frm_search, text="ID:", bg="#f0f0f0").grid(row=0, column=0, sticky="w")
        entry_search = tk.Entry(frm_search, width=10)
        entry_search.grid(row=0, column=1, padx=5)

        subject_entries = {}

        def search_student():
            sid_text = entry_search.get().strip()
            if not sid_text:
                messagebox.showerror("Error", "Enter ID.")
                return
            try:
                sid = int(sid_text)
            except:
                messagebox.showerror("Error", "Invalid ID.")
                return

            students = load_students()
            for s in students:
                if s["id"] == sid:
                    # Clear previous entries
                    for w in subject_entries.values():
                        w.destroy()
                    subject_entries.clear()

                    tk.Label(frm_search, text=f"Name: {s['name']} | Age: {s['age']} | Class: {s['grade']}", bg="#f0f0f0").grid(row=1, columnspan=2, pady=2)

                    row_offset = 2
                    for i, (sub_name, score) in enumerate(s.get("subjects", {}).items()):
                        tk.Label(frm_search, text=f"{sub_name}:", bg="#f0f0f0").grid(row=i+row_offset, column=0, sticky="w")
                        ent = tk.Entry(frm_search, width=10)
                        ent.grid(row=i+row_offset, column=1, sticky="w")
                        ent.insert(0, str(score))
                        subject_entries[sub_name] = ent

                    def save_subjects():
                        for sub_name, ent in subject_entries.items():
                            try:
                                val = int(ent.get().strip())
                                s["subjects"][sub_name] = val
                            except:
                                messagebox.showerror("Error", f"Invalid score for {sub_name}. Must be integer.")
                                return
                        save_students(students)
                        messagebox.showinfo("Success", "Grades updated.")
                        refresh_list()

                    tk.Button(frm_search, text="Save Grades", bg="#4a90e2", fg="white", command=save_subjects).grid(row=row_offset+len(subject_entries), columnspan=2, pady=5)
                    return

            messagebox.showerror("Error", "Student not found.")

        tk.Button(frm_search, text="Search", bg="#4a90e2", fg="white", command=search_student).grid(row=0, column=2, padx=5)

        # ----- Delete Student -----
        frm_delete = tk.LabelFrame(win, text="Delete Student", padx=10, pady=10, bg="#f0f0f0")
        frm_delete.pack(fill="x", padx=15, pady=10)

        tk.Label(frm_delete, text="ID to delete:", bg="#f0f0f0").grid(row=0, column=0, sticky="w")
        entry_delete = tk.Entry(frm_delete, width=10)
        entry_delete.grid(row=0, column=1)

        def delete_student():
            sid_text = entry_delete.get().strip()
            if not sid_text:
                messagebox.showerror("Error", "Enter ID.")
                return
            try:
                sid = int(sid_text)
            except:
                messagebox.showerror("Error", "Invalid ID.")
                return

            students = load_students()
            new_students = [s for s in students if s["id"] != sid]
            if len(new_students) == len(students):
                messagebox.showerror("Error", "Student not found.")
                return
            save_students(new_students)

            # Also delete user
            users = safe_load_json(USERS_FILE, [default_user])
            users = [u for u in users if u.get("student_id") != sid]
            safe_save_json(USERS_FILE, users)

            messagebox.showinfo("Success", "Student deleted.")
            entry_delete.delete(0, tk.END)
            refresh_list()

        tk.Button(frm_delete, text="Delete", bg="#e74c3c", fg="white", command=delete_student).grid(row=1, columnspan=2, pady=5)

    # ---------- Student Dashboard ----------
    elif role == "student":
        frm_student = tk.LabelFrame(win, text=f"Welcome {username}", padx=10, pady=10, bg="#f0f0f0")
        frm_student.pack(fill="both", expand=True, padx=15, pady=15)

        tk.Label(frm_student, text="Enter Your ID to View Grades:", bg="#f0f0f0").pack(pady=5)
        entry_id = tk.Entry(frm_student, width=15)
        entry_id.pack(pady=5)

        grade_text = tk.Text(frm_student, width=50, height=10)
        grade_text.pack(pady=5)

        def show_grades():
            sid_text = entry_id.get().strip()
            if not sid_text:
                messagebox.showerror("Error", "Enter ID.")
                return
            try:
                sid = int(sid_text)
            except:
                messagebox.showerror("Error", "Invalid ID.")
                return

            students = load_students()
            for s in students:
                if s["id"] == sid:
                    grade_text.delete(1.0, tk.END)
                    grade_text.insert(tk.END, f"Name: {s['name']}\nClass: {s['grade']}\n")
                    for sub, val in s["subjects"].items():
                        grade_text.insert(tk.END, f"{sub}: {val}\n")
                    return
            messagebox.showerror("Error", "Student not found.")

        tk.Button(frm_student, text="Show Grades", bg="#4a90e2", fg="white", command=show_grades).pack(pady=5)

# ---------- Login Window ----------
def login_window():
    root = tk.Tk()
    root.title("Login System")
    root.geometry("320x250")
    root.config(bg="#f0f0f0")

    tk.Label(root, text="Login", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

    tk.Label(root, text="Username:", bg="#f0f0f0").pack()
    entry_user = tk.Entry(root)
    entry_user.pack(pady=2)

    tk.Label(root, text="Password:", bg="#f0f0f0").pack()
    entry_pass = tk.Entry(root, show="*")
    entry_pass.pack(pady=2)

    def check_login():
        username = entry_user.get().strip()
        password = entry_pass.get().strip()
        users = safe_load_json(USERS_FILE, [default_user])
        for u in users:
            if u.get("username") == username and u.get("password") == password:
                messagebox.showinfo("Success", "Login successful.")
                open_student_window(root, u["role"], username)
                return
        messagebox.showerror("Error", "Invalid username or password.")

    tk.Button(root, text="Login", bg="#4a90e2", fg="white", command=check_login).pack(pady=10)

    root.mainloop()

# ---------- Main ----------
if __name__ == "__main__":
    login_window()
