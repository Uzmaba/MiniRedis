
class Protocol:
    """
    Simplified RESP2-inspired protocol implementation.

    Supported response types:
    + Simple strings
    - Errors
    : Integers
    $ Bulk strings
    * Arrays
    """

    @staticmethod
    def encode(response):
        if isinstance(response, dict) and "error" in response:
            message = str(response["error"])
            return f"-{message}\r\n".encode("utf-8")

        if response is None:
            return b"$-1\r\n"

        if isinstance(response, bool):
            return f":{int(response)}\r\n".encode("utf-8")

        if isinstance(response, int):
            return f":{response}\r\n".encode("utf-8")

        if isinstance(response, list):
            encoded = f"*{len(response)}\r\n".encode("utf-8")

            for item in response:
                encoded += Protocol.encode(item)

            return encoded

        if isinstance(response, str):
            data = response.encode("utf-8")
            return (
                f"${len(data)}\r\n".encode("utf-8")
                + data
                + b"\r\n"
            )

        if isinstance(response, float):
            return Protocol.encode(str(response))

        if isinstance(response, dict):
            return Protocol.encode(str(response))

        return Protocol.encode(str(response))

    @staticmethod
    def decode(data):
        """
        Decode one RESP-style response from bytes.
        Returns the decoded value and remaining bytes.
        """

        if not data:
            raise ValueError("Empty protocol data")

        marker = data[:1]

        if marker in (b"+", b"-", b":"):
            end = data.find(b"\r\n")

            if end == -1:
                raise ValueError("Incomplete protocol response")

            value = data[1:end].decode("utf-8")
            remaining = data[end + 2:]

            if marker == b":":
                return int(value), remaining

            if marker == b"-":
                return {"error": value}, remaining

            return value, remaining

        if marker == b"$":
            end = data.find(b"\r\n")

            if end == -1:
                raise ValueError("Incomplete bulk string")

            length = int(data[1:end])

            if length == -1:
                return None, data[end + 2:]

            if length < -1:
                raise ValueError("Invalid bulk string length")

            start = end + 2
            finish = start + length

            if len(data) < finish + 2:
                raise ValueError("Incomplete bulk string")

            if data[finish:finish + 2] != b"\r\n":
                raise ValueError("Invalid bulk string terminator")

            value = data[start:finish].decode("utf-8")
            return value, data[finish + 2:]

        if marker == b"*":
            end = data.find(b"\r\n")

            if end == -1:
                raise ValueError("Incomplete array header")

            count = int(data[1:end])

            if count == -1:
                return None, data[end + 2:]

            if count < -1:
                raise ValueError("Invalid array length")

            remaining = data[end + 2:]
            values = []

            for _ in range(count):
                value, remaining = Protocol.decode(remaining)
                values.append(value)

            return values, remaining

        raise ValueError("Unknown protocol marker")
