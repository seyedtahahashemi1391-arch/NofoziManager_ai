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
        invalid_rooms = [(3, 1), (21, 1), (8, 0), (8, 8)]
        for players, impostors in invalid_rooms:
            with self.subTest(players=players, impostors=impostors):
                with self.assertRaises(ValueError):
                    self.db.add_room(players, impostors)

    def test_list_is_newest_first(self):
        first_id = self.db.add_room(8, 2)
        second_id = self.db.add_room(10, 2)
        rooms = self.db.list_rooms()
        self.assertEqual([room["id"] for room in rooms], [second_id, first_id])

    def test_delete_missing_room_returns_false(self):
        self.assertFalse(self.db.delete_room(9999))
        self.assertEqual(self.db.count(), 0)


if __name__ == "__main__":
    unittest.main()
