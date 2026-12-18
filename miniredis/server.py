
import json
import socketserver

from miniredis.commands import CommandProcessor
from miniredis.storage import Storage


class MiniRedisHandler(socketserver.StreamRequestHandler):

    def handle(self):
        processor = self.server.processor

        print(f"Client connected: {self.client_address}")

        while True:
            line = self.rfile.readline()

            if not line:
                break

            try:
                command = line.decode("utf-8").strip()
                result = processor.execute(command)

                response = json.dumps(result) + "\n"

                self.wfile.write(response.encode("utf-8"))
                self.wfile.flush()

            except Exception as error:
                response = json.dumps({
                    "error": str(error)
                }) + "\n"

                self.wfile.write(response.encode("utf-8"))
                self.wfile.flush()

        print(f"Client disconnected: {self.client_address}")


class MiniRedisServer:

    def __init__(self, host="127.0.0.1", port=6380):
        self.storage = Storage()
        self.storage.load()

        self.processor = CommandProcessor(self.storage)

        self.server = socketserver.ThreadingTCPServer(
            (host, port),
            MiniRedisHandler
        )

        self.server.processor = self.processor
        self.server.daemon_threads = True
        self.server.allow_reuse_address = True

    def start(self):
        print("MiniRedis server started!")
        print("Listening on port 6380...")

        try:
            self.server.serve_forever()

        except KeyboardInterrupt:
            print("\nShutting down MiniRedis...")

        finally:
            self.storage.save()
            self.server.server_close()
            print("Server stopped.")
