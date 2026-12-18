
import json
import os
import random
import threading
import time


class Storage:
    def __init__(self):
        self.data = {}
        self.expiry = {}
        self.lock = threading.RLock()
        self.started_at = time.time()

    # Remove a key if its expiration time has passed
    def _cleanup(self, key):
        if key in self.expiry and time.time() >= self.expiry[key]:
            self.data.pop(key, None)
            self.expiry.pop(key, None)

    # Remove all expired keys
    def _cleanup_all(self):
        for key in list(self.data):
            self._cleanup(key)

    # SET command
    def set(self, key, value, ex=None):
        with self.lock:
            if ex is not None and ex <= 0:
                self.data.pop(key, None)
                self.expiry.pop(key, None)
                return "OK"

            self.data[key] = str(value)

            if ex is not None:
                self.expiry[key] = time.time() + ex
            else:
                self.expiry.pop(key, None)

            return "OK"

    # GET command
    def get(self, key):
        with self.lock:
            self._cleanup(key)
            return self.data.get(key)

    # DEL command
    def delete(self, key):
        with self.lock:
            self._cleanup(key)

            existed = key in self.data

            self.data.pop(key, None)
            self.expiry.pop(key, None)

            return int(existed)

    # EXISTS command
    def exists(self, key):
        with self.lock:
            self._cleanup(key)
            return int(key in self.data)

    # KEYS command
    def keys(self):
        with self.lock:
            self._cleanup_all()
            return sorted(self.data)

    # EXPIRE command
    def expire(self, key, seconds):
        with self.lock:
            self._cleanup(key)

            if key not in self.data:
                return 0

            if seconds <= 0:
                self.data.pop(key, None)
                self.expiry.pop(key, None)
                return 1

            self.expiry[key] = time.time() + seconds

            return 1

    # TTL command
    def ttl(self, key):
        with self.lock:
            self._cleanup(key)

            if key not in self.data:
                return -2

            if key not in self.expiry:
                return -1

            return max(
                0,
                int(self.expiry[key] - time.time())
            )

    # PERSIST command
    def persist(self, key):
        with self.lock:
            self._cleanup(key)

            if key not in self.data or key not in self.expiry:
                return 0

            self.expiry.pop(key)

            return 1

    # INCR command
    def incr(self, key):
        return self.incrby(key, 1)

    # DECR command
    def decr(self, key):
        return self.decrby(key, 1)

    # INCRBY command
    def incrby(self, key, amount):
        with self.lock:
            self._cleanup(key)

            try:
                value = int(self.data.get(key, "0"))
            except (ValueError, TypeError):
                raise ValueError("Value is not an integer")

            result = value + int(amount)

            self.data[key] = str(result)

            return result

    # DECRBY command
    def decrby(self, key, amount):
        return self.incrby(key, -int(amount))

    # APPEND command
    def append(self, key, value):
        with self.lock:
            self._cleanup(key)

            result = str(self.data.get(key, "")) + str(value)

            self.data[key] = result

            return len(result)

    # MGET command
    def mget(self, keys):
        with self.lock:
            result = []

            for key in keys:
                self._cleanup(key)
                result.append(self.data.get(key))

            return result

    # MSET command
    def mset(self, pairs):
        with self.lock:
            for key, value in pairs:
                self.data[key] = str(value)
                self.expiry.pop(key, None)

            return "OK"

    # MSETNX command
    def msetnx(self, pairs):
        with self.lock:
            for key, _ in pairs:
                self._cleanup(key)

            if any(key in self.data for key, _ in pairs):
                return 0

            for key, value in pairs:
                self.data[key] = str(value)
                self.expiry.pop(key, None)

            return 1

    # FLUSHDB command
    def flushdb(self):
        with self.lock:
            self.data.clear()
            self.expiry.clear()

            return "OK"

    # DBSIZE command
    def dbsize(self):
        with self.lock:
            self._cleanup_all()

            return len(self.data)

    # RANDOMKEY command
    def randomkey(self):
        with self.lock:
            self._cleanup_all()

            return random.choice(list(self.data)) if self.data else None

    # TYPE command
    def type(self, key):
        with self.lock:
            self._cleanup(key)

            return "string" if key in self.data else "none"

    # RENAME command
    def rename(self, old_key, new_key):
        with self.lock:
            self._cleanup(old_key)

            if old_key not in self.data:
                raise ValueError("Key does not exist")

            if old_key == new_key:
                return "OK"

            self._cleanup(new_key)

            self.data[new_key] = self.data.pop(old_key)

            if old_key in self.expiry:
                self.expiry[new_key] = self.expiry.pop(old_key)
            else:
                self.expiry.pop(new_key, None)

            return "OK"

    # INFO command
    def info(self):
        with self.lock:
            self._cleanup_all()

            memory_estimate = sum(
                len(key.encode("utf-8")) +
                len(value.encode("utf-8"))
                for key, value in self.data.items()
            )

            return {
                "engine": "MiniRedis",
                "version": "2.0",
                "keys": len(self.data),
                "uptime_seconds": int(
                    time.time() - self.started_at
                ),
                "memory_estimate_bytes": memory_estimate
            }

    # SAVE command
    def save(self, filename="miniredis_data.json"):
        with self.lock:
            self._cleanup_all()

            payload = {
                "data": self.data,
                "expiry": self.expiry
            }

            temp_file = filename + ".tmp"

            try:
                with open(temp_file, "w", encoding="utf-8") as file:
                    json.dump(payload, file, indent=4)

                os.replace(temp_file, filename)

            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)

            return "OK"

    # LOAD database from JSON
    def load(self, filename="miniredis_data.json"):
        if not os.path.exists(filename):
            return False

        with open(filename, "r", encoding="utf-8") as file:
            payload = json.load(file)

        if not isinstance(payload, dict):
            raise ValueError("Invalid database file")

        data = payload.get("data", {})
        expiry = payload.get("expiry", {})

        if not isinstance(data, dict) or not isinstance(expiry, dict):
            raise ValueError("Invalid database structure")

        with self.lock:
            self.data = data
            self.expiry = expiry

            self._cleanup_all()

        return True
