
import socketserver
import threading

from miniredis.protocol import Protocol


MAX_COMMAND_BYTES = 65536


class MiniRedisRequestHandler(socketserver.StreamRequestHandler):
    def handle(self):
        server = self.server

        with server.metrics_lock:
            server.active_connections += 1

        try:
            self.request.settimeout(60)

            while True:
                line = self.rfile.readline(MAX_COMMAND_BYTES + 1)

                if not line:
                    break

                if len(line) > MAX_COMMAND_BYTES:
                    self.wfile.write(
                        Protocol.encode({"error": "Command is too large"})
                    )
                    self.wfile.flush()
                    break

                try:
                    command = line.decode("utf-8").strip()

                    if not command:
                        continue

                    response = server.processor.execute(command)
                    self.wfile.write(Protocol.encode(response))
                    self.wfile.flush()

                except UnicodeDecodeError:
                    self.wfile.write(
                        Protocol.encode({"error": "Invalid UTF-8 command"})
                    )
                    self.wfile.flush()

                except Exception as error:
                    self.wfile.write(
                        Protocol.encode({"error": str(error)})
                    )
                    self.wfile.flush()

        except (ConnectionError, OSError, TimeoutError):
            pass

        finally:
            with server.metrics_lock:
                server.active_connections -= 1


class ThreadedMiniRedisServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, storage, processor):
        self.storage = storage
        self.processor = processor

        self.active_connections = 0
        self.metrics_lock = threading.Lock()

        super().__init__(address, MiniRedisRequestHandler)


def create_server(host="127.0.0.1", port=6380):
    from miniredis.runtime import storage, processor

    return ThreadedMiniRedisServer(
        (host, port),
        storage,
        processor
    )


def start_server(host="127.0.0.1", port=6380):
    server = create_server(host, port)

    print(f"MiniRedis TCP server running on {host}:{port}")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nShutting down MiniRedis TCP server...")

    finally:
        server.server_close()


if __name__ == "__main__":
    start_server()
