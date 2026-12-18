
import threading

from werkzeug.serving import make_server

from miniredis.server import create_server
from miniredis.runtime import storage
from web import app


def main():
    http_server = None
    tcp_server = None
    web_thread = None

    try:
        http_server = make_server(
            "127.0.0.1",
            5000,
            app,
            threaded=True
        )

        tcp_server = create_server(
            "127.0.0.1",
            6380
        )

        web_thread = threading.Thread(
            target=http_server.serve_forever,
            daemon=True
        )

        web_thread.start()

        print("----------------------------------")
        print("          MiniRedis v2.0")
        print("----------------------------------")
        print("Dashboard: http://127.0.0.1:5000")
        print("TCP Server: 127.0.0.1:6380")
        print("Both services are running.")
        print("Press CTRL+C to stop.")
        print("----------------------------------")

        tcp_server.serve_forever()

    except KeyboardInterrupt:
        print("\nShutting down MiniRedis...")

    finally:
        if tcp_server is not None:
            tcp_server.server_close()

        if http_server is not None:
            http_server.shutdown()
            http_server.server_close()

        if web_thread is not None:
            web_thread.join(timeout=2)

        storage.save()
        print("Database saved. MiniRedis stopped.")


if __name__ == "__main__":
    main()
