
import socket

from miniredis.protocol import encode_response, read_command


class MiniRedisClient:

    def __init__(self, host="127.0.0.1", port=6380):
        self.connection = socket.create_connection((host, port))
        self.reader = self.connection.makefile("rb")

    def execute(self, command):
        parts = command.split()

        # Encode command arguments as a RESP array.
        request = b"*" + str(len(parts)).encode() + b"\r\n"

        for part in parts:
            data = part.encode("utf-8")
            request += b"$" + str(len(data)).encode() + b"\r\n"
            request += data + b"\r\n"

        self.connection.sendall(request)

        # Read the RESP response.
        return self.read_response()

    def read_response(self):
        line = self.reader.readline()

        if not line:
            raise ConnectionError("Server disconnected")

        if line.startswith(b"+"):
            return line[1:].decode().strip()

        if line.startswith(b":"):
            return int(line[1:].strip())

        if line.startswith(b"-"):
            return {"error": line[1:].decode().strip()}

        if line.startswith(b"$"):
            length = int(line[1:].strip())

            if length == -1:
                return None

            data = self.reader.read(length)
            self.reader.read(2)
            return data.decode("utf-8")

        if line.startswith(b"*"):
            count = int(line[1:].strip())
            return [self.read_response() for _ in range(count)]

        raise ValueError("Invalid RESP response")

    def close(self):
        self.reader.close()
        self.connection.close()


if __name__ == "__main__":
    client = MiniRedisClient()

    print("Connected to MiniRedis RESP server!")
    print("Type EXIT to disconnect.")

    try:
        while True:
            command = input("miniredis> ")

            if command.upper() == "EXIT":
                break

            print(client.execute(command))

    except (ConnectionError, OSError) as error:
        print(f"Connection error: {error}")

    finally:
        client.close()
