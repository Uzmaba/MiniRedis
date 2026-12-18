
import threading

from flask import Flask, jsonify, render_template, request

from miniredis.server import MiniRedisServer
from miniredis.commands import CommandProcessor

app = Flask(__name__)

# Create one shared MiniRedis server and storage engine.
redis_server = MiniRedisServer()
storage = redis_server.storage
processor = redis_server.processor


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/status")
def status():
    return jsonify({
        "status": "Online",
        "engine": "MiniRedis",
        "version": "1.0",
        "keys": len(storage.keys())
    })


@app.route("/api/keys", methods=["GET"])
def get_keys():
    result = []

    for key in storage.keys():
        result.append({
            "key": key,
            "value": storage.get(key),
            "ttl": storage.ttl(key)
        })

    return jsonify(result)


@app.route("/api/keys", methods=["POST"])
def set_key():
    body = request.get_json(silent=True) or {}

    key = body.get("key")
    value = body.get("value")
    seconds = body.get("ttl")

    if not isinstance(key, str) or not key.strip():
        return jsonify({"error": "Key cannot be empty"}), 400

    if not isinstance(value, str):
        return jsonify({"error": "Value must be text"}), 400

    try:
        if seconds is not None and seconds != "":
            if isinstance(seconds, bool):
                raise ValueError()
            seconds = int(seconds)
        else:
            seconds = None

        storage.set(key, value, ex=seconds)

        return jsonify({"message": "Key saved successfully"})

    except (ValueError, TypeError):
        return jsonify({"error": "TTL must be a whole number"}), 400


@app.route("/api/keys/<path:key>", methods=["DELETE"])
def delete_key(key):
    deleted = storage.delete(key)

    if not deleted:
        return jsonify({"error": "Key not found"}), 404

    return jsonify({"message": "Key deleted successfully"})


@app.route("/api/keys/<path:key>/expire", methods=["POST"])
def expire_key(key):
    body = request.get_json(silent=True) or {}

    try:
        seconds = body.get("seconds")

        if isinstance(seconds, bool):
            raise ValueError()

        seconds = int(seconds)

        result = storage.expire(key, seconds)

        if not result:
            return jsonify({"error": "Key not found"}), 404

        return jsonify({"message": "Expiration updated"})

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid expiration time"}), 400


@app.route("/api/keys/<path:key>/persist", methods=["POST"])
def persist_key(key):
    result = storage.persist(key)

    if not result:
        return jsonify({"error": "Key does not exist or has no expiration"}), 400

    return jsonify({"message": "Expiration removed"})


@app.route("/api/command", methods=["POST"])
def execute_command():
    body = request.get_json(silent=True) or {}
    command = body.get("command")

    if not isinstance(command, str) or not command.strip():
        return jsonify({"error": "Enter a command"}), 400

    result = processor.execute(command)

    if isinstance(result, dict) and "error" in result:
        return jsonify(result), 400

    return jsonify({"result": result})


if __name__ == "__main__":
    # Run the TCP server in the background.
    tcp_thread = threading.Thread(
        target=redis_server.server.serve_forever,
        daemon=True
    )
    tcp_thread.start()

    print("MiniRedis TCP server running on port 6380")
    print("MiniRedis dashboard: http://127.0.0.1:5000")

    try:
        app.run(
            host="127.0.0.1",
            port=5000,
            debug=False,
            use_reloader=False
        )
    finally:
        redis_server.server.shutdown()
        storage.save()
        redis_server.server.server_close()
