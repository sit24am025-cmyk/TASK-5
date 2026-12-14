import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(APP_DIR, "settings.json")      # remembers the chosen file
DEFAULT_FILE = os.path.join(APP_DIR, "tasks.json")


# ---------- remember the chosen save location ----------
def load_path():
    try:
        with open(SETTINGS, "r", encoding="utf-8") as f:
            path = json.load(f).get("path")
        if path and os.path.isdir(os.path.dirname(path)):
            return path
    except (OSError, ValueError, AttributeError):
        pass
    return DEFAULT_FILE


def remember_path(path):
    try:
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump({"path": path}, f)
    except OSError:
        pass


# ---------- File I/O with error handling ----------
def load_tasks(path):
    """Read tasks from path. Returns [] if missing, empty or corrupted."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("Unexpected file format")
        return data
    except (json.JSONDecodeError, ValueError):
        messagebox.showwarning("Invalid file", f"{os.path.basename(path)} is not a valid task file. Starting with an empty list.")
    except PermissionError:
        messagebox.showerror("Error", "No permission to read that file.")
    except OSError as e:
        messagebox.showerror("Error", f"Could not read file:\n{e}")
    return []


def save_tasks(tasks, path):
    """Write tasks to path. Returns True on success."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4)
        return True
    except PermissionError:
        messagebox.showerror("Error", "No permission to write to that folder. Choose another folder with Save As.")
    except OSError as e:
        messagebox.showerror("Error", f"Could not save file:\n{e}")
    return False


# ---------- GUI ----------
class TaskApp:
    def __init__(self, root):
        self.root = root
        root.title("Task Manager")
        root.geometry("600x500")
        root.minsize(520, 420)

        self.path = load_path()
        self.tasks = load_tasks(self.path)
        self.selected_id = None

        top = ttk.Frame(root, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="Task title:").pack(side="left")
        self.entry = ttk.Entry(top)
        self.entry.pack(side="left", fill="x", expand=True, padx=8)
        self.entry.bind("<Return>", lambda e: self.add_task())

        btns = ttk.Frame(root, padding=(12, 0))
        btns.pack(fill="x")
        for text, cmd in (("Add", self.add_task), ("Update Title", self.update_task),
                          ("Toggle Done", self.toggle_done), ("Delete", self.delete_task)):
            ttk.Button(btns, text=text, command=cmd).pack(side="left", padx=2)

        table_frame = ttk.Frame(root, padding=12)
        table_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, columns=("id", "title", "status"),
                                 show="headings", selectmode="browse")
        for col, text, width, stretch in (("id", "ID", 50, False), ("title", "Title", 340, True),
                                          ("status", "Status", 90, False)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, stretch=stretch,
                             anchor="w" if col == "title" else "center")
        self.tree.tag_configure("done", foreground="gray")
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # File location controls
        loc = ttk.LabelFrame(root, text="Save location", padding=8)
        loc.pack(fill="x", padx=12, pady=(0, 8))
        self.path_var = tk.StringVar()
        ttk.Label(loc, textvariable=self.path_var, wraplength=400).pack(side="left", fill="x", expand=True)
        ttk.Button(loc, text="Save As...", command=self.save_as).pack(side="right", padx=2)
        ttk.Button(loc, text="Open File...", command=self.open_file).pack(side="right", padx=2)

        self.status = tk.StringVar()
        ttk.Label(root, textvariable=self.status, anchor="w", padding=(12, 0, 12, 6)).pack(fill="x")
        self.refresh()

    # ----- file location -----
    def save_as(self):
        """Pick a folder and file name; tasks are saved there from now on."""
        path = filedialog.asksaveasfilename(
            title="Choose folder and file name",
            initialdir=os.path.dirname(self.path), initialfile=os.path.basename(self.path),
            defaultextension=".json",
            filetypes=[("Task files", "*.json *.txt"), ("All files", "*.*")])
        if path and save_tasks(self.tasks, path):
            self.path = path
            remember_path(path)
            self.refresh()

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Open task file", initialdir=os.path.dirname(self.path),
            filetypes=[("Task files", "*.json *.txt"), ("All files", "*.*")])
        if path:
            self.tasks = load_tasks(path)
            self.path = path
            remember_path(path)
            self.selected_id = None
            self.refresh()

    # ----- helpers -----
    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for t in self.tasks:
            self.tree.insert("", "end", iid=str(t["id"]),
                             values=(t["id"], t["title"], "Done" if t["done"] else "Pending"),
                             tags=("done",) if t["done"] else ())
        done = sum(1 for t in self.tasks if t["done"])
        self.path_var.set(self.path)
        self.status.set(f"{len(self.tasks)} tasks, {done} done")

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if sel:
            self.selected_id = int(sel[0])
            task = self.get_task(self.selected_id)
            if task:
                self.entry.delete(0, "end")
                self.entry.insert(0, task["title"])

    def get_task(self, task_id):
        return next((t for t in self.tasks if t["id"] == task_id), None)

    def require_selection(self):
        task = self.get_task(self.selected_id) if self.selected_id is not None else None
        if task is None:
            messagebox.showinfo("Select a task", "Please select a task from the list first.")
        return task

    def commit(self):
        if save_tasks(self.tasks, self.path):
            self.refresh()
            return True
        return False

    # ----- CRUD -----
    def add_task(self):
        title = self.entry.get().strip()
        if not title:
            messagebox.showwarning("Empty title", "Task title cannot be empty.")
            return
        new_id = max((t["id"] for t in self.tasks), default=0) + 1
        self.tasks.append({"id": new_id, "title": title, "done": False})
        if self.commit():
            self.entry.delete(0, "end")

    def update_task(self):
        task = self.require_selection()
        if not task:
            return
        title = self.entry.get().strip()
        if not title:
            messagebox.showwarning("Empty title", "Task title cannot be empty.")
            return
        task["title"] = title
        self.commit()

    def toggle_done(self):
        task = self.require_selection()
        if task:
            task["done"] = not task["done"]
            self.commit()

    def delete_task(self):
        task = self.require_selection()
        if task and messagebox.askyesno("Delete", f"Delete '{task['title']}'?"):
            self.tasks.remove(task)
            self.selected_id = None
            if self.commit():
                self.entry.delete(0, "end")


if __name__ == "__main__":
    root = tk.Tk()
    TaskApp(root)
    root.mainloop()
