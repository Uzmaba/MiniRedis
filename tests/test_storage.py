
import os
import tempfile
import time
import unittest

from miniredis.storage import Storage


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.db = Storage()

    def test_set_and_get(self):
        self.db.set("name", "Uzma")
        self.assertEqual(self.db.get("name"), "Uzma")

    def test_missing_key(self):
        self.assertIsNone(self.db.get("unknown"))

    def test_delete(self):
        self.db.set("city", "Solapur")
        self.assertEqual(self.db.delete("city"), 1)
        self.assertEqual(self.db.delete("city"), 0)

    def test_exists(self):
        self.db.set("age", "21")
        self.assertEqual(self.db.exists("age"), 1)
        self.assertEqual(self.db.exists("missing"), 0)

    def test_expiration(self):
        self.db.set("session", "active", ex=1)
        time.sleep(1.1)
        self.assertIsNone(self.db.get("session"))

    def test_persist(self):
        self.db.set("token", "abc", ex=60)
        self.assertEqual(self.db.persist("token"), 1)
        self.assertEqual(self.db.ttl("token"), -1)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "test.json")

            self.db.set("course", "Python")
            self.db.save(path)

            new_db = Storage()

            self.assertTrue(new_db.load(path))
            self.assertEqual(new_db.get("course"), "Python")


if __name__ == "__main__":
    unittest.main()
