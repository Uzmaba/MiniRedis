
import unittest

from miniredis.protocol import Protocol


class TestProtocol(unittest.TestCase):

    def test_string(self):
        encoded = Protocol.encode("hello")
        decoded, remaining = Protocol.decode(encoded)

        self.assertEqual(decoded, "hello")
        self.assertEqual(remaining, b"")

    def test_integer(self):
        encoded = Protocol.encode(42)
        decoded, _ = Protocol.decode(encoded)

        self.assertEqual(decoded, 42)

    def test_null(self):
        encoded = Protocol.encode(None)
        decoded, _ = Protocol.decode(encoded)

        self.assertIsNone(decoded)

    def test_array(self):
        encoded = Protocol.encode(["one", "two", "three"])
        decoded, _ = Protocol.decode(encoded)

        self.assertEqual(decoded, ["one", "two", "three"])

    def test_error(self):
        encoded = Protocol.encode({"error": "Invalid command"})
        decoded, _ = Protocol.decode(encoded)

        self.assertEqual(decoded, {"error": "Invalid command"})


if __name__ == "__main__":
    unittest.main()
