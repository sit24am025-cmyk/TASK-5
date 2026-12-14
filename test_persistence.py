"""Tests for Step 3: persistence of task data. Run: python test_persistence.py"""
import os
import tempfile
import unittest

from task_manager_cli import load_tasks, save_tasks


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "tasks.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_missing_file_gives_empty_list(self):
        self.assertEqual(load_tasks(self.path), [])

    def test_saved_tasks_are_loaded_back(self):
        tasks = [{"id": 1, "title": "Buy milk", "done": False},
                 {"id": 2, "title": "Study", "done": True}]
        self.assertTrue(save_tasks(tasks, self.path))
        self.assertEqual(load_tasks(self.path), tasks)

    def test_update_and_delete_persist(self):
        tasks = [{"id": 1, "title": "A", "done": False}, {"id": 2, "title": "B", "done": False}]
        save_tasks(tasks, self.path)
        loaded = load_tasks(self.path)
        loaded[0]["done"] = True
        loaded.pop(1)
        save_tasks(loaded, self.path)
        self.assertEqual(load_tasks(self.path), [{"id": 1, "title": "A", "done": True}])

    def test_corrupted_file_does_not_crash(self):
        with open(self.path, "w") as f:
            f.write("{ not valid json")
        self.assertEqual(load_tasks(self.path), [])

    def test_wrong_format_does_not_crash(self):
        with open(self.path, "w") as f:
            f.write('{"id": 1}')
        self.assertEqual(load_tasks(self.path), [])

    def test_save_to_bad_folder_returns_false(self):
        self.assertFalse(save_tasks([], os.path.join(self.dir.name, "nope", "t.json")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
