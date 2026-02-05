import tkinter as tk
from tkinter import ttk, messagebox

from sqlite_repo import SQLiteRepo
from firestore_repo import FirestoreRepo

# ===== init repos =====
sqlite_repo = SQLiteRepo()

# ปรับได้: ถ้าอยากปิดการ sync ก็ set เป็น False
ENABLE_FIRESTORE_SYNC = True
fs_repo = None
if ENABLE_FIRESTORE_SYNC:
    try:
        fs_repo = FirestoreRepo()
    except Exception as e:
        fs_repo = None
        messagebox.showwarning("Firestore", f"เชื่อม Firestore ไม่ได้ (ยังใช้ SQLite ได้ปกติ)\n{e}")

# =========================
# Functions
# =========================
def fetch_data():
    for row in tree.get_children():
        tree.delete(row)
    try:
        rows = sqlite_repo.list_students()
        for r in rows:
            tree.insert("", "end", values=r)
    except Exception as e:
        messagebox.showerror("Error", f"อ่านข้อมูลไม่ได้: {e}")

def validate_form():
    name = name_var.get().strip()
    age = age_var.get().strip()
    major = major_var.get().strip()

    if not name or not age or not major:
        messagebox.showwarning("Warning", "กรุณากรอกข้อมูลให้ครบ")
        return None

    try:
        age_int = int(age)
    except:
        messagebox.showwarning("Warning", "Age ต้องเป็นตัวเลขจำนวนเต็ม")
        return None

    return name, age_int, major

def add_data():
    v = validate_form()
    if not v:
        return
    name, age_int, major = v

    try:
        sqlite_id = sqlite_repo.add_student(name, age_int, major)

        # sync to Firestore
        if fs_repo:
            try:
                fs_repo.upsert_student(sqlite_id, name, age_int, major)
            except Exception as e:
                messagebox.showwarning("Firestore", f"เพิ่มใน SQLite สำเร็จ แต่ส่งขึ้น Firestore ไม่ได้\n{e}")

        fetch_data()
        clear_form()
    except Exception as e:
        messagebox.showerror("Error", f"เพิ่มข้อมูลไม่ได้: {e}")

def update_data():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "กรุณาเลือกข้อมูล")
        return

    values = tree.item(selected, "values")
    student_id = int(values[0])

    v = validate_form()
    if not v:
        return
    name, age_int, major = v

    try:
        sqlite_repo.update_student(student_id, name, age_int, major)

        if fs_repo:
            try:
                fs_repo.upsert_student(student_id, name, age_int, major)
            except Exception as e:
                messagebox.showwarning("Firestore", f"อัปเดตใน SQLite สำเร็จ แต่ส่งขึ้น Firestore ไม่ได้\n{e}")

        fetch_data()
        clear_form()
    except Exception as e:
        messagebox.showerror("Error", f"แก้ไขข้อมูลไม่ได้: {e}")

def delete_data():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Warning", "กรุณาเลือกข้อมูล")
        return

    values = tree.item(selected, "values")
    student_id = int(values[0])

    if not messagebox.askyesno("Confirm", "ต้องการลบข้อมูลนี้ใช่ไหม?"):
        return

    try:
        sqlite_repo.delete_student(student_id)

        if fs_repo:
            try:
                fs_repo.delete_student(student_id)
            except Exception as e:
                messagebox.showwarning("Firestore", f"ลบใน SQLite สำเร็จ แต่ลบใน Firestore ไม่ได้\n{e}")

        fetch_data()
        clear_form()
    except Exception as e:
        messagebox.showerror("Error", f"ลบข้อมูลไม่ได้: {e}")

def clear_form():
    name_var.set("")
    age_var.set("")
    major_var.set("")

def select_item(event):
    selected = tree.focus()
    if selected:
        student_id, name, age, major = tree.item(selected, "values")
        name_var.set(name)
        age_var.set(age)
        major_var.set(major)

def on_close():
    sqlite_repo.close()
    root.destroy()

# =========================
# UI
# =========================
root = tk.Tk()
root.title("CRUD Tkinter - SQLite + Firestore Sync")
root.geometry("780x420")
root.protocol("WM_DELETE_WINDOW", on_close)

name_var = tk.StringVar()
age_var = tk.StringVar()
major_var = tk.StringVar()

frame_form = tk.Frame(root)
frame_form.pack(pady=10)

tk.Label(frame_form, text="Name").grid(row=0, column=0, sticky="w")
tk.Entry(frame_form, textvariable=name_var, width=30).grid(row=0, column=1, padx=6)

tk.Label(frame_form, text="Age").grid(row=1, column=0, sticky="w")
tk.Entry(frame_form, textvariable=age_var, width=30).grid(row=1, column=1, padx=6)

tk.Label(frame_form, text="Major").grid(row=2, column=0, sticky="w")
tk.Entry(frame_form, textvariable=major_var, width=30).grid(row=2, column=1, padx=6)

frame_btn = tk.Frame(root)
frame_btn.pack(pady=10)

tk.Button(frame_btn, text="Add", width=10, command=add_data).grid(row=0, column=0, padx=5)
tk.Button(frame_btn, text="Update", width=10, command=update_data).grid(row=0, column=1, padx=5)
tk.Button(frame_btn, text="Delete", width=10, command=delete_data).grid(row=0, column=2, padx=5)
tk.Button(frame_btn, text="Clear", width=10, command=clear_form).grid(row=0, column=3, padx=5)
tk.Button(frame_btn, text="Refresh", width=10, command=fetch_data).grid(row=0, column=4, padx=5)

columns = ("ID", "Name", "Age", "Major")
tree = ttk.Treeview(root, columns=columns, show="headings")
tree.pack(fill="both", expand=True, padx=10, pady=5)

for col in columns:
    tree.heading(col, text=col)

tree.column("ID", width=80, anchor="center")
tree.column("Name", width=220)
tree.column("Age", width=80, anchor="center")
tree.column("Major", width=200)

tree.bind("<<TreeviewSelect>>", select_item)

fetch_data()
root.mainloop()
