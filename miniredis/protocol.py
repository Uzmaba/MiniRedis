
def encode_response(value):
    """Convert Python values into RESP format."""

    if value is None:
        return b"$-1\r\n"

    if isinstance(value, int):
        return f":{value}\r\n".encode()

    if isinstance(value, str):
        encoded = value.encode("utf-8")
        return f"${len(encoded)}\r\n".encode() + encoded + b"\r\n"

    if isinstance(value, list):
        response = f"*{len(value)}\r\n".encode()

        for item in value:
            response += encode_response(item)

        return response

    if isinstance(value, dict):
        import json
        value = json.dumps(value)

        return encode_response(value)

    return encode_response(str(value))


import shlex


def read_command(reader):
    """Read and decode a RESP command from a network stream."""

    line = reader.readline()

    if not line:
        return None

    # Check whether this is a RESP array.
    if not line.startswith(b"*"):
        return line.decode("utf-8").strip()

    count = int(line[1:].strip())

    arguments = []

    for _ in range(count):
        # Read the bulk string header.
        header = reader.readline()

        if not header.startswith(b"$"):
            raise ValueError("Invalid RESP bulk string")

        length = int(header[1:].strip())

        # Read the actual argument.
        data = reader.read(length)

        # Consume the trailing CRLF.
        ending = reader.read(2)

        if len(data) != length or ending != b"\r\n":
            raise ValueError("Invalid RESP data")

        arguments.append(data.decode("utf-8"))

    return shlex.join(arguments)
