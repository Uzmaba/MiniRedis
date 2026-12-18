
import socket

from miniredis.protocol import Protocol


class MiniRedisClient:
    def __init__(self, host="127.0.0.1", port=6380):
        self.host = host
        self.port = port
        self.socket = None
        self.buffer = b""

    def connect(self):
        self.socket = socket.create_connection(
            (self.host, self.port),
            timeout=10
        )
        self.socket.settimeout(None)
        print(f"Connected to MiniRedis at {self.host}:{self.port}")

    def execute(self, command):
        if self.socket is None:
            raise ConnectionError("Client is not connected")

        self.socket.sendall(command.encode("utf-8") + b"\n")

        while True:
            if self.buffer:
                try:
                    response, remaining = Protocol.decode(self.buffer)
                    self.buffer = remaining
                    return response
                except ValueError as error:
                    if not str(error).startswith("Incomplete"):
                        raise

            chunk = self.socket.recv(4096)

            if not chunk:
                raise ConnectionError("Server disconnected")

            self.buffer += chunk

    def close(self):
        if self.socket:
            self.socket.close()
            self.socket = None

    def run(self):
        self.connect()

        try:
            while True:
                command = input("MiniRedis> ").strip()

                if command.upper() in ("EXIT", "QUIT"):
                    break

                if not command:
                    continue

                try:
                    print(self.execute(command))
                except (ConnectionError, OSError) as error:
                    print("Connection error:", error)
                    break

        finally:
            self.close()


if __name__ == "__main__":
    MiniRedisClient().run()
