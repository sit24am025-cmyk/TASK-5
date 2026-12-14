"""Console version of the Task Manager (CRUD + file persistence)."""
import json
import os

FILENAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


# ---------- File I/O with error handling ----------
def load_tasks(path=FILENAME):
    """Read tasks from file. Returns an empty list if nothing is saved or the file is bad."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("Unexpected file format")
        return data
    except (json.JSONDecodeError, ValueError):
        print("Warning: file is corrupted. Starting with an empty task list.")
    except PermissionError:
        print("Error: no permission to read the file.")
    except OSError as e:
        print(f"Error reading file: {e}")
    return []


def save_tasks(tasks, path=FILENAME):
    """Write all tasks to file. Returns True on success."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4)
        return True
    except PermissionError:
        print("Error: no permission to write to the file.")
    except OSError as e:
        print(f"Error saving file: {e}")
    return False


# ---------- CRUD operations ----------
def add_task(tasks):
    title = input("Task title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return
    new_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": new_id, "title": title, "done": False})
    save_tasks(tasks)
    print("Task added.")


def view_tasks(tasks):
    if not tasks:
        print("No tasks yet.")
        return
    for t in tasks:
        print(f"[{'x' if t['done'] else ' '}] {t['id']}. {t['title']}")


def ask_id():
    try:
        return int(input("Task ID: "))
    except ValueError:
        print("Please enter a valid number.")
        return None


def update_task(tasks):
    task_id = ask_id()
    if task_id is None:
        return
    for t in tasks:
        if t["id"] == task_id:
            new_title = input(f"New title [{t['title']}]: ").strip()
            if new_title:
                t["title"] = new_title
            done = input("Mark as done? (y/n): ").strip().lower()
            if done in ("y", "n"):
                t["done"] = done == "y"
            save_tasks(tasks)
            print("Task updated.")
            return
    print("Task not found.")


def delete_task(tasks):
    task_id = ask_id()
    if task_id is None:
        return
    for t in tasks:
        if t["id"] == task_id:
            tasks.remove(t)
            save_tasks(tasks)
            print("Task deleted.")
            return
    print("Task not found.")


def main():
    tasks = load_tasks()
    while True:
        print("\n1. Add  2. View  3. Update  4. Delete  5. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            view_tasks(tasks)
        elif choice == "3":
            update_task(tasks)
        elif choice == "4":
            delete_task(tasks)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
