
import socketserver

from miniredis.commands import CommandProcessor
from miniredis.storage import Storage
from miniredis.protocol import read_command, encode_response


class MiniRedisHandler(socketserver.StreamRequestHandler):

    def handle(self):
        processor = self.server.processor

        print(f"Client connected: {self.client_address}")

        while True:
            try:
                command = read_command(self.rfile)

                if command is None:
                    break

                result = processor.execute(command)

                self.wfile.write(encode_response(result))
                self.wfile.flush()

            except Exception as error:
                self.wfile.write(
                    encode_response({"error": str(error)})
                )
                self.wfile.flush()

        print(f"Client disconnected: {self.client_address}")


class MiniRedisServer:

    def __init__(self, host="127.0.0.1", port=6380):
        self.storage = Storage()
        self.storage.load()

        self.processor = CommandProcessor(self.storage)

        class ThreadedServer(socketserver.ThreadingTCPServer):
            allow_reuse_address = True

        self.server = ThreadedServer(
            (host, port),
            MiniRedisHandler
        )

        self.server.processor = self.processor
        self.server.daemon_threads = True

    def start(self):
        print("MiniRedis RESP server started!")
        print("Listening on port 6380...")

        try:
            self.server.serve_forever()

        except KeyboardInterrupt:
            print("\nShutting down MiniRedis...")

        finally:
            self.storage.save()
            self.server.server_close()
            print("Server stopped.")
