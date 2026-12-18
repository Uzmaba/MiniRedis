
import shlex


class CommandProcessor:
    def __init__(self, storage):
        self.storage = storage

    def execute(self, command):
        try:
            parts = shlex.split(command)

            if not parts:
                return {"error": "Empty command"}

            cmd = parts[0].upper()

            if cmd == "PING":
                return "PONG"

            if cmd == "SET":
                if len(parts) not in (3, 5):
                    return {"error": "Usage: SET key value [EX seconds]"}

                ex = None

                if len(parts) == 5:
                    if parts[3].upper() != "EX":
                        return {"error": "Expected EX"}

                    ex = int(parts[4])

                return self.storage.set(parts[1], parts[2], ex)

            if cmd == "GET":
                if len(parts) != 2:
                    return {"error": "Usage: GET key"}

                return self.storage.get(parts[1])

            if cmd == "DEL":
                if len(parts) < 2:
                    return {"error": "Usage: DEL key [key ...]"}

                return sum(
                    self.storage.delete(key)
                    for key in parts[1:]
                )

            if cmd == "EXISTS":
                if len(parts) != 2:
                    return {"error": "Usage: EXISTS key"}

                return self.storage.exists(parts[1])

            if cmd == "KEYS":
                if len(parts) != 1:
                    return {"error": "Usage: KEYS"}

                return self.storage.keys()

            if cmd == "EXPIRE":
                if len(parts) != 3:
                    return {"error": "Usage: EXPIRE key seconds"}

                return self.storage.expire(
                    parts[1],
                    int(parts[2])
                )

            if cmd == "TTL":
                if len(parts) != 2:
                    return {"error": "Usage: TTL key"}

                return self.storage.ttl(parts[1])

            if cmd == "PERSIST":
                if len(parts) != 2:
                    return {"error": "Usage: PERSIST key"}

                return self.storage.persist(parts[1])

            if cmd == "SAVE":
                if len(parts) != 1:
                    return {"error": "Usage: SAVE"}

                return self.storage.save()

            if cmd == "INFO":
                return {
                    "keys": len(self.storage.keys()),
                    "engine": "MiniRedis",
                    "version": "1.0"
                }

            return {"error": f"Unknown command: {cmd}"}

        except (ValueError, IndexError) as error:
            return {"error": str(error)}

        except Exception as error:
            return {"error": f"Internal error: {error}"}
