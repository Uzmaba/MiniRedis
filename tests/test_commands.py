
import unittest

from miniredis.storage import Storage
from miniredis.commands import CommandProcessor


class TestCommands(unittest.TestCase):

    def setUp(self):
        self.storage = Storage()
        self.processor = CommandProcessor(self.storage)

    def test_ping(self):
        self.assertEqual(self.processor.execute("PING"), "PONG")

    def test_set_get(self):
        self.processor.execute("SET name Uzma")
        self.assertEqual(self.processor.execute("GET name"), "Uzma")

    def test_increment(self):
        self.processor.execute("SET count 10")
        self.assertEqual(self.processor.execute("INCR count"), 11)

    def test_multiple_set_get(self):
        self.processor.execute("MSET a 1 b 2")
        self.assertEqual(
            self.processor.execute("MGET a b"),
            ["1", "2"]
        )

    def test_unknown_command(self):
        result = self.processor.execute("UNKNOWN")
        self.assertIn("error", result)

    def test_invalid_command(self):
        result = self.processor.execute("SET")
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
