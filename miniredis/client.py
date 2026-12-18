
import json
import socket


class MiniRedisClient:

    def __init__(self, host="127.0.0.1", port=6380):
        self.connection = socket.create_connection(
            (host, port)
        )

        self.reader = self.connection.makefile(
            "r",
            encoding="utf-8"
        )

    def execute(self, command):
        self.connection.sendall(
            (command + "\n").encode("utf-8")
        )

        response = self.reader.readline()

        if not response:
            raise ConnectionError("Server disconnected")

        return json.loads(response)

    def close(self):
        self.reader.close()
        self.connection.close()


if __name__ == "__main__":

    client = MiniRedisClient()

    print("Connected to MiniRedis!")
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
