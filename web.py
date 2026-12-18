
import threading

from flask import Flask, jsonify, render_template, request

from miniredis.runtime import storage, processor


app = Flask(__name__)

command_history = []
history_lock = threading.Lock()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/stats")
def stats():
    info = storage.info()

    return jsonify({
        **info,
        "commands_processed": processor.command_count
    })


@app.route("/api/keys")
def get_keys():
    search = request.args.get("search", "").lower()

    keys = storage.keys()

    if search:
        keys = [key for key in keys if search in key.lower()]

    result = []

    for key in keys:
        result.append({
            "key": key,
            "value": storage.get(key),
            "type": storage.type(key),
            "ttl": storage.ttl(key)
        })

    return jsonify(result)


@app.route("/api/keys", methods=["POST"])
def add_key():
    body = request.get_json(silent=True) or {}

    key = body.get("key")
    value = body.get("value")
    ttl = body.get("ttl")

    if not isinstance(key, str) or not key.strip() or value is None:
        return jsonify({
            "error": "A valid key and value are required"
        }), 400

    try:
        if ttl not in (None, ""):
            ttl = int(ttl)

            if ttl <= 0:
                return jsonify({
                    "error": "TTL must be positive"
                }), 400
        else:
            ttl = None

        result = storage.set(key, value, ttl)

        return jsonify({"message": result})

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid TTL"}), 400


@app.route("/api/keys/<key>", methods=["PUT"])
def update_key(key):
    body = request.get_json(silent=True) or {}

    if "value" not in body:
        return jsonify({"error": "Value is required"}), 400

    storage.set(key, body["value"])

    return jsonify({"message": "Key updated"})


@app.route("/api/keys/<key>", methods=["DELETE"])
def delete_key(key):
    deleted = storage.delete(key)

    return jsonify({"deleted": deleted})


@app.route("/api/keys/<key>/expire", methods=["POST"])
def set_expiry(key):
    body = request.get_json(silent=True) or {}

    try:
        seconds = int(body.get("seconds"))
    except (ValueError, TypeError):
        return jsonify({
            "error": "Valid seconds are required"
        }), 400

    result = storage.expire(key, seconds)

    return jsonify({
        "success": bool(result),
        "ttl": storage.ttl(key)
    })


@app.route("/api/keys/<key>/persist", methods=["POST"])
def persist_key(key):
    result = storage.persist(key)

    return jsonify({"success": bool(result)})


@app.route("/api/command", methods=["POST"])
def execute_command():
    body = request.get_json(silent=True) or {}
    command = body.get("command", "")

    if not isinstance(command, str) or not command.strip():
        return jsonify({"error": "Command is required"}), 400

    result = processor.execute(command)

    with history_lock:
        command_history.append({
            "command": command,
            "result": result
        })

        if len(command_history) > 100:
            command_history.pop(0)

    return jsonify({"result": result})


@app.route("/api/history")
def history():
    with history_lock:
        return jsonify(list(reversed(command_history)))


@app.route("/api/save", methods=["POST"])
def save_database():
    try:
        storage.save()

        return jsonify({
            "message": "Database saved successfully"
        })

    except OSError as error:
        return jsonify({"error": str(error)}), 500


@app.route("/api/flush", methods=["POST"])
def flush_database():
    storage.flushdb()

    return jsonify({"message": "Database cleared"})


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
