
import os
import tempfile
import unittest

from miniredis.storage import Storage


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.storage = Storage()

    def test_set_and_get(self):
        self.storage.set("name", "Uzma")
        self.assertEqual(self.storage.get("name"), "Uzma")

    def test_missing_key(self):
        self.assertIsNone(self.storage.get("missing"))

    def test_delete(self):
        self.storage.set("key", "value")
        self.assertEqual(self.storage.delete("key"), 1)
        self.assertEqual(self.storage.delete("key"), 0)

    def test_exists(self):
        self.storage.set("key", "value")
        self.assertEqual(self.storage.exists("key"), 1)
        self.assertEqual(self.storage.exists("missing"), 0)

    def test_increment(self):
        self.storage.set("count", "10")
        self.assertEqual(self.storage.incr("count"), 11)

    def test_decrement(self):
        self.storage.set("count", "10")
        self.assertEqual(self.storage.decr("count"), 9)

    def test_increment_by(self):
        self.assertEqual(self.storage.incrby("count", 5), 5)

    def test_decrement_by(self):
        self.assertEqual(self.storage.decrby("count", 3), -3)

    def test_append(self):
        self.storage.set("name", "Mini")
        self.storage.append("name", "Redis")
        self.assertEqual(self.storage.get("name"), "MiniRedis")

    def test_multiple_get(self):
        self.storage.mset([
            ("a", "1"),
            ("b", "2")
        ])
        self.assertEqual(
            self.storage.mget(["a", "b", "c"]),
            ["1", "2", None]
        )

    def test_multiple_set_nx(self):
        self.assertEqual(
            self.storage.msetnx([("a", "1"), ("b", "2")]),
            1
        )
        self.assertEqual(
            self.storage.msetnx([("a", "3"), ("c", "4")]),
            0
        )
        self.assertIsNone(self.storage.get("c"))

    def test_rename(self):
        self.storage.set("old", "value")
        self.storage.rename("old", "new")
        self.assertIsNone(self.storage.get("old"))
        self.assertEqual(self.storage.get("new"), "value")

    def test_database_size(self):
        self.storage.set("a", "1")
        self.storage.set("b", "2")
        self.assertEqual(self.storage.dbsize(), 2)

    def test_flush_database(self):
        self.storage.set("a", "1")
        self.storage.flushdb()
        self.assertEqual(self.storage.dbsize(), 0)

    def test_type(self):
        self.storage.set("key", "value")
        self.assertEqual(self.storage.type("key"), "string")
        self.assertEqual(self.storage.type("missing"), "none")

    def test_expiration(self):
        self.storage.set("temporary", "value", ex=30)
        self.assertGreaterEqual(self.storage.ttl("temporary"), 0)

    def test_persist(self):
        self.storage.set("temporary", "value", ex=30)
        self.assertEqual(self.storage.persist("temporary"), 1)
        self.assertEqual(self.storage.ttl("temporary"), -1)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "database.json")

            self.storage.set("name", "MiniRedis")
            self.storage.save(filename)

            new_storage = Storage()
            self.assertTrue(new_storage.load(filename))
            self.assertEqual(new_storage.get("name"), "MiniRedis")


if __name__ == "__main__":
    unittest.main()
