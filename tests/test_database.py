import tempfile
import unittest
from pathlib import Path

from app.database import Database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Database(str(Path(self.temp_dir.name) / "test.sqlite3"))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_list_delete(self):
        room_id = self.db.add_room(8, 2)
        self.assertEqual(self.db.count(), 1)
        self.assertEqual(self.db.list_rooms()[0]["id"], room_id)
        self.assertTrue(self.db.delete_room(room_id))
        self.assertEqual(self.db.count(), 0)

    def test_reject_invalid_room(self):
        with self.assertRaises(ValueError):
            self.db.add_room(3, 1)
        with self.assertRaises(ValueError):
            self.db.add_room(8, 8)


if __name__ == "__main__":
    unittest.main()
