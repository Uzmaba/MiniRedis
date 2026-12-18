
import shlex
import threading


class CommandProcessor:
    def __init__(self, storage):
        self.storage = storage
        self._command_count = 0
        self._count_lock = threading.Lock()

    @property
    def command_count(self):
        with self._count_lock:
            return self._command_count

    def execute(self, command):
        if not isinstance(command, str):
            return {"error": "Command must be a string"}

        try:
            parts = shlex.split(command)
        except ValueError as error:
            return {"error": f"Invalid command syntax: {error}"}

        if not parts:
            return None

        with self._count_lock:
            self._command_count += 1

        name = parts[0].upper()
        args = parts[1:]

        try:
            # CONNECTION COMMANDS
            if name == "PING":
                if len(args) > 1:
                    return {"error": "Usage: PING [message]"}
                return args[0] if args else "PONG"

            # STRING COMMANDS
            elif name == "SET":
                if len(args) not in (2, 4):
                    return {"error": "Usage: SET key value [EX seconds]"}

                key, value = args[0], args[1]
                expiry = None

                if len(args) == 4:
                    if args[2].upper() != "EX":
                        return {"error": "Expected EX before expiration"}
                    expiry = int(args[3])

                    if expiry <= 0:
                        return {"error": "Expiration must be positive"}

                return self.storage.set(key, value, expiry)

            elif name == "GET":
                if len(args) != 1:
                    return {"error": "Usage: GET key"}
                return self.storage.get(args[0])

            elif name == "DEL":
                if not args:
                    return {"error": "Usage: DEL key [key ...]"}

                deleted = 0
                for key in args:
                    deleted += self.storage.delete(key)
                return deleted

            elif name == "EXISTS":
                if not args:
                    return {"error": "Usage: EXISTS key [key ...]"}

                return sum(self.storage.exists(key) for key in args)

            elif name == "APPEND":
                if len(args) != 2:
                    return {"error": "Usage: APPEND key value"}
                return self.storage.append(args[0], args[1])

            elif name == "MGET":
                if not args:
                    return {"error": "Usage: MGET key [key ...]"}
                return self.storage.mget(args)

            elif name == "MSET":
                if len(args) < 2 or len(args) % 2 != 0:
                    return {"error": "Usage: MSET key value [key value ...]"}

                pairs = [
                    (args[i], args[i + 1])
                    for i in range(0, len(args), 2)
                ]
                return self.storage.mset(pairs)

            elif name == "MSETNX":
                if len(args) < 2 or len(args) % 2 != 0:
                    return {"error": "Usage: MSETNX key value [key value ...]"}

                pairs = [
                    (args[i], args[i + 1])
                    for i in range(0, len(args), 2)
                ]
                return self.storage.msetnx(pairs)

            # NUMERIC COMMANDS
            elif name == "INCR":
                if len(args) != 1:
                    return {"error": "Usage: INCR key"}
                return self.storage.incr(args[0])

            elif name == "DECR":
                if len(args) != 1:
                    return {"error": "Usage: DECR key"}
                return self.storage.decr(args[0])

            elif name == "INCRBY":
                if len(args) != 2:
                    return {"error": "Usage: INCRBY key amount"}
                return self.storage.incrby(args[0], int(args[1]))

            elif name == "DECRBY":
                if len(args) != 2:
                    return {"error": "Usage: DECRBY key amount"}
                return self.storage.decrby(args[0], int(args[1]))

            # KEY MANAGEMENT COMMANDS
            elif name == "KEYS":
                if len(args) > 1 or (args and args[0] != "*"):
                    return {"error": "Usage: KEYS *"}
                return self.storage.keys()

            elif name == "TYPE":
                if len(args) != 1:
                    return {"error": "Usage: TYPE key"}
                return self.storage.type(args[0])

            elif name == "RENAME":
                if len(args) != 2:
                    return {"error": "Usage: RENAME old_key new_key"}
                return self.storage.rename(args[0], args[1])

            elif name == "RANDOMKEY":
                if args:
                    return {"error": "Usage: RANDOMKEY"}
                return self.storage.randomkey()

            elif name == "DBSIZE":
                if args:
                    return {"error": "Usage: DBSIZE"}
                return self.storage.dbsize()

            elif name == "FLUSHDB":
                if args:
                    return {"error": "Usage: FLUSHDB"}
                return self.storage.flushdb()

            # EXPIRATION COMMANDS
            elif name == "EXPIRE":
                if len(args) != 2:
                    return {"error": "Usage: EXPIRE key seconds"}
                return self.storage.expire(args[0], int(args[1]))

            elif name == "TTL":
                if len(args) != 1:
                    return {"error": "Usage: TTL key"}
                return self.storage.ttl(args[0])

            elif name == "PERSIST":
                if len(args) != 1:
                    return {"error": "Usage: PERSIST key"}
                return self.storage.persist(args[0])

            # DATABASE COMMANDS
            elif name == "SAVE":
                if args:
                    return {"error": "Usage: SAVE"}
                return self.storage.save()

            elif name == "INFO":
                if args:
                    return {"error": "Usage: INFO"}

                info = self.storage.info()
                info["commands_processed"] = self.command_count
                return info

            else:
                return {"error": f"Unknown command: {name}"}

        except ValueError as error:
            return {"error": str(error)}

        except TypeError as error:
            return {"error": str(error)}

        except OSError as error:
            return {"error": f"Storage error: {error}"}
