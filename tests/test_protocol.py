
import io
import unittest

from miniredis.protocol import encode_response, read_command


class TestRESPProtocol(unittest.TestCase):

    def test_encode_string(self):
        self.assertEqual(
            encode_response("PONG"),
            b"$4\r\nPONG\r\n"
        )

    def test_encode_integer(self):
        self.assertEqual(
            encode_response(42),
            b":42\r\n"
        )

    def test_encode_none(self):
        self.assertEqual(
            encode_response(None),
            b"$-1\r\n"
        )

    def test_encode_array(self):
        self.assertEqual(
            encode_response(["a", "b"]),
            b"*2\r\n$1\r\na\r\n$1\r\nb\r\n"
        )

    def test_read_resp_command(self):
        message = (
            b"*3\r\n"
            b"$3\r\nSET\r\n"
            b"$4\r\nname\r\n"
            b"$4\r\nUzma\r\n"
        )

        reader = io.BytesIO(message)

        self.assertEqual(
            read_command(reader),
            "SET name Uzma"
        )

    def test_read_inline_command(self):
        reader = io.BytesIO(b"PING\r\n")

        self.assertEqual(read_command(reader), "PING")


if __name__ == "__main__":
    unittest.main()
