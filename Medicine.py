import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry
import sqlite3, os, shutil
from datetime import date

DB = "dispensary.db"

# ---------- Database ----------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            phone TEXT,
            visit_date TEXT,
            report_path TEXT
        )
   """)
    conn.commit()
    conn.close()

# ---------- Functions ----------
def browse_report():
    path = filedialog.askopenfilename(title="Select Report File", filetypes=[("All Files", "*.*")])
    if path:
        entry_report_path.set(path)



def save_patient():
    name, age, phone = entry_name.get(), entry_age.get(), entry_phone.get()
    visit_date, report = entry_date.get(), entry_report_path.get()
    if not name or not phone:
        messagebox.showerror("Error", "Name and Phone are required!")
        return
    if not phone.isdigit() or len(phone) != 10:
        messagebox.showerror("Error", "Phone number must be exactly 10 digits!")
        return

    try:
        age = int(age) if age else None
    except:
        messagebox.showerror("Error", "Age must be a number!")
        return

    saved_path = None
    if report:
        os.makedirs("reports", exist_ok=True)
        filename = os.path.basename(report)
        saved_path = os.path.join("reports", filename)
        shutil.copy(report, saved_path)

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO patients (name, age, phone, visit_date, report_path) VALUES (?, ?, ?, ?, ?)",
              (name, age, phone, visit_date, saved_path))
    conn.commit()
    conn.close()
    clear_form()
    load_table()
    messagebox.showinfo("Saved", "Patient record added successfully!")

def delete_patient(pid):
    if messagebox.askyesno("Confirm", "Are you sure to delete this patient?"):
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("DELETE FROM patients WHERE id=?", (pid,))
        conn.commit()
        conn.close()
        load_table()
        messagebox.showinfo("Deleted", "Patient deleted successfully!")

def open_update_popup(pid):
    edit_win = tk.Toplevel(root)
    edit_win.title(f"Edit Patient ID {pid}")
    edit_win.geometry("450x500")
    edit_win.config(bg="#808080")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM patients WHERE id=?", (pid,))
    patient = c.fetchone()
    conn.close()

    tk.Label(edit_win, text="Name:", bg="#808080", font=("Segoe UI", 12)).pack(pady=(20, 0))
    name_entry = tk.Entry(edit_win, width=30, font=("Segoe UI", 12))
    name_entry.insert(0, patient[1])
    name_entry.pack(pady=5)

    tk.Label(edit_win, text="Age:", bg="#808080", font=("Segoe UI", 12)).pack(pady=(10, 0))
    age_entry = tk.Entry(edit_win, width=10, font=("Segoe UI", 12))
    age_entry.insert(0, patient[2] if patient[2] else "")
    age_entry.pack(pady=5)

    vcmd = (root.register(validate_phone), "%P")
    tk.Label(edit_win, text="Phone:", bg="#808080", font=("Segoe UI", 12)).pack(pady=(10, 0))
    phone_entry = tk.Entry(edit_win, width=20, font=("Segoe UI", 12), validate="key", validatecommand=vcmd)
    phone_entry.insert(0, patient[3])
    phone_entry.pack(pady=5)

    tk.Label(edit_win, text="Visit Date:", bg="#808080", font=("Segoe UI", 12)).pack(pady=(10, 0))
    date_entry = DateEntry(edit_win, width=15, font=("Segoe UI", 12), date_pattern="yyyy-mm-dd")
    date_entry.set_date(patient[4])
    date_entry.pack(pady=5)

    tk.Label(edit_win, text="Report File:", bg="#808080", font=("Segoe UI", 13)).pack(pady=(10, 0))
    report_path = tk.StringVar(value=patient[5] if patient[5] else "")

    tk.Entry(edit_win, textvariable=report_path, width=35, font=("Segoe UI", 11), state="readonly").pack(pady=5)

    # ---- NEW browse function ONLY for update popup ----
    def browse_new_report():
        new_file = filedialog.askopenfilename(title="Select New Report", filetypes=[("All Files", "*.*")])
        if new_file:
            report_path.set(new_file)

    tk.Button(edit_win, text="Browse Report", bg="#2D89EF", fg="white",
              font=("Segoe UI", 10, "bold"), command=browse_new_report).pack(pady=5)

    def save_changes():
        name = name_entry.get().strip()
        age = age_entry.get().strip()
        phone = phone_entry.get().strip()
        vdate = date_entry.get().strip()
        report = report_path.get().strip()

        if not name or not phone:
            messagebox.showerror("Error", "Name and Phone required!")
            return

        saved_path = patient[5]  # keep old file if not replaced

        # If NEW file selected → copy to reports/
        if report and os.path.isfile(report):
            os.makedirs("reports", exist_ok=True)
            filename = os.path.basename(report)
            new_path = os.path.join("reports", filename)
            shutil.copy(report, new_path)
            saved_path = new_path

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("""
            UPDATE patients SET name=?, age=?, phone=?, visit_date=?, report_path=? WHERE id=?
        """, (name, age, phone, vdate, saved_path, pid))
        conn.commit()
        conn.close()

        edit_win.destroy()
        load_table()
        messagebox.showinfo("Success", "Patient updated successfully!")

    tk.Button(edit_win, text="Save Changes", bg="#27AE60", fg="white",
              font=("Segoe UI", 12, "bold"), command=save_changes).pack(pady=20)

def open_report(pid):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT report_path FROM patients WHERE id=?", (pid,))
    report = c.fetchone()
    conn.close()

    if not report or not report[0]:
        messagebox.showerror("Error", "No report file linked to this patient.")
        return
    path = report[0]
    if os.path.exists(path):
        os.startfile(path)
    else:
        messagebox.showerror("Error", f"File not found:\n{path}")

def clear_form():
    entry_name.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_phone.delete(0, tk.END)
    entry_date.set_date(date.today())
    entry_report_path.set("")

def load_table(search_term=None, from_date=None, to_date=None):
    for i in table.get_children():
        table.delete(i)

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    query = "SELECT * FROM patients WHERE 1=1"
    params = []

    if search_term:
        query += " AND (name LIKE ? OR phone LIKE ?)"
        params += [f"%{search_term}%", f"%{search_term}%"]

    if from_date and to_date:
        query += " AND (visit_date BETWEEN ? AND ?)"
        params += [from_date, to_date]

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()

    for r in rows:
        pid, name, age, phone, vdate, report = r
        table.insert("", "end", values=(pid, name, age, phone, vdate, os.path.basename(report) if report else ""))

    update_total_count()

def search_records():
    search_term = search_var.get().strip()
    from_date = from_date_entry.get_date()
    to_date = to_date_entry.get_date()
    load_table(search_term, from_date, to_date)

def reset_search():
    search_var.set("")
    from_date_entry.set_date(date.today())
    to_date_entry.set_date(date.today())
    load_table()

def update_total_count():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM patients")
    count = c.fetchone()[0]
    conn.close()
    total_label.config(text=f"🧑‍⚕️ Total Patients: {count}")

# ---------- GUI ----------
root = tk.Tk()
root.title("💊 Private Dispensary Management System")
root.geometry("1150x780")
root.config(bg="#E8EEF1")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background="#EAF0F1", foreground="black", rowheight=30, fieldbackground="#EAF0F1")
style.configure("Treeview.Heading", font=("Segoe UI", 12, "bold"), background="#2D89EF", foreground="white")
style.map("Treeview", background=[("selected", "#74B9FF")])

def validate_phone(new_value):
    """Allow only digits and max length 10"""
    return new_value.isdigit() and len(new_value) <= 10 or new_value == ""

# ---------- Header ----------
tk.Label(root, text="🏥 PRIVATE DISPENSARY MANAGEMENT SYSTEM", bg="#2D89EF", fg="white",
         font=("Segoe UI", 20, "bold"), pady=15).pack(fill="x")

total_label = tk.Label(
    root,
    text="🧑‍⚕️ Total Patients: 0",
    font=("Segoe UI", 13, "bold"),
    fg="black",
    bg="#c0c0c0",
    padx=12,
    pady=6
)
total_label.pack(pady=8)

# ---------- Search + Filter ----------
filter_frame = tk.LabelFrame(root, text="🔍 Search & Filter", bg="#E8EEF1", fg="#2C3E50", font=("Segoe UI", 14, "bold"))
filter_frame.pack(fill="x", padx=20, pady=10)

tk.Label(filter_frame, text="Search (Name/Phone):", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=0, column=0, padx=10)
search_var = tk.StringVar()
tk.Entry(filter_frame, textvariable=search_var, width=25, font=("Segoe UI", 11)).grid(row=0, column=1, padx=10)

tk.Label(filter_frame, text="From:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=0, column=2)
from_date_entry = DateEntry(filter_frame, width=12, font=("Segoe UI", 11), date_pattern="yyyy-mm-dd")
from_date_entry.grid(row=0, column=3, padx=5)

tk.Label(filter_frame, text="To:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=0, column=4)
to_date_entry = DateEntry(filter_frame, width=12, font=("Segoe UI", 11), date_pattern="yyyy-mm-dd")
to_date_entry.grid(row=0, column=5, padx=5)

tk.Button(filter_frame, text="Search", bg="#27AE60", fg="white", font=("Segoe UI", 10, "bold"), command=search_records).grid(row=0, column=6, padx=10)


# ---------- Patient Form ----------
form_frame = tk.LabelFrame(root, text="Patient Details", bg="#E8EEF1", fg="#2D3436", font=("Segoe UI", 14, "bold"))
form_frame.pack(fill="x", padx=20, pady=10)

tk.Label(form_frame, text="Name:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=0, column=0, padx=10)
entry_name = tk.Entry(form_frame, font=("Segoe UI", 11), width=25)
entry_name.grid(row=0, column=1, padx=10)

tk.Label(form_frame, text="Age:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=0, column=2)
entry_age = tk.Entry(form_frame, font=("Segoe UI", 11), width=10)
entry_age.grid(row=0, column=3, padx=10)

tk.Label(form_frame, text="Phone:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=1, column=0, padx=10)
entry_phone = tk.Entry(form_frame, font=("Segoe UI", 11), width=25)
entry_phone.grid(row=1, column=1, padx=10)

tk.Label(form_frame, text="Visit Date:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=1, column=2)
entry_date = DateEntry(form_frame, width=12, font=("Segoe UI", 11), date_pattern="yyyy-mm-dd")
entry_date.grid(row=1, column=3, padx=10)

tk.Label(form_frame, text="Report File:", bg="#E8EEF1", font=("Segoe UI", 11)).grid(row=2, column=0, padx=10)
entry_report_path = tk.StringVar()
tk.Entry(form_frame, textvariable=entry_report_path, width=40, font=("Segoe UI", 11), state="readonly").grid(row=2, column=1, padx=10)
tk.Button(form_frame, text="Browse", bg="#2D89EF", fg="white", font=("Segoe UI", 10, "bold"),
          command=browse_report).grid(row=2, column=2, padx=5)

tk.Button(form_frame, text="Add Patient", bg="#27AE60", fg="white", font=("Segoe UI", 11, "bold"),
          command=save_patient).grid(row=2, column=3, padx=10)
tk.Button(form_frame, text="Reset", bg="#E74C3C", fg="white", font=("Segoe UI", 11, "bold"), command=reset_search).grid(row=2, column=4, padx=10)

# ---------- Table ----------
table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = ("ID", "Name", "Age", "Phone", "Date", "Report")
table = ttk.Treeview(table_frame, columns=columns, show="headings")
for col in columns:
    table.heading(col, text=col)
    table.column(col, anchor="center", width=160)

scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
table.configure(yscroll=scroll.set)
scroll.pack(side="right", fill="y")
table.pack(fill="both", expand=True)

# Add custom context menu for Update/Delete/Open
def on_right_click(event):
    iid = table.identify_row(event.y)
    if iid:
        table.selection_set(iid)
        pid = table.item(iid)['values'][0]

        menu = tk.Menu(root, tearoff=0, bg="#ecf0f1", font=("Segoe UI", 11))
        menu.add_command(label="📝 Update", command=lambda: open_update_popup(pid))
        menu.add_command(label="🗑️ Delete", command=lambda: delete_patient(pid))
        menu.add_command(label="📂 Open Report", command=lambda: open_report(pid))
        menu.post(event.x_root, event.y_root)

table.bind("<Button-3>", on_right_click)

# ---------- Initialize ----------
init_db()
load_table()
root.mainloop()
