# Task Manager (Task 5: CRUD with file persistence)

A task manager that stores tasks permanently in a text (JSON) file.

## Files
| File | Purpose |
|------|---------|
| `task_manager_gui.py` | Desktop app (Tkinter) with Save As / Open File to choose the folder |
| `task_manager_cli.py` | Console version of the same app |
| `test_persistence.py` | Automated tests for saving, loading and error handling |
| `tasks.json` | Task data file (sample data included; created automatically if missing) |
| `settings.json` | Created by the GUI to remember the chosen save location |

## Requirements
Python 3.8+ only. No packages to install (Tkinter ships with Python).

## Run
```
python task_manager_gui.py     # desktop interface
python task_manager_cli.py     # console version
python test_persistence.py     # run the tests
```

## Features
- Create, read, update and delete tasks, and mark them done
- Tasks are saved automatically after every change and loaded at startup
- Choose where the file is saved (GUI: Save As... / Open File...)

## Error handling
- Missing file: starts with an empty list
- Corrupted or wrongly formatted file: warning shown, no crash
- Permission or disk errors: message shown, no crash
- Empty titles and non-numeric IDs are rejected

## Testing persistence manually
1. Add tasks, close the app, run it again: tasks are still there.
2. Mark a task done, restart: it stays done.
3. Break `tasks.json` (delete a bracket), restart: a warning appears instead of a crash.
4. Delete `tasks.json`, restart: the app starts empty.
