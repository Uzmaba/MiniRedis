
import json
import os
import threading
import time


class Storage:
    def __init__(self):
        self.data = {}
        self.expiry = {}
        self.lock = threading.RLock()

    def _cleanup(self, key):
        if key in self.expiry and time.time() >= self.expiry[key]:
            self.data.pop(key, None)
            self.expiry.pop(key, None)

    def set(self, key, value, ex=None):
        with self.lock:
            self.data[key] = value

            if ex is not None:
                if ex <= 0:
                    self.data.pop(key, None)
                    self.expiry.pop(key, None)
                    return "OK"

                self.expiry[key] = time.time() + ex
            else:
                self.expiry.pop(key, None)

            return "OK"

    def get(self, key):
        with self.lock:
            self._cleanup(key)
            return self.data.get(key)

    def delete(self, key):
        with self.lock:
            self._cleanup(key)
            existed = key in self.data

            self.data.pop(key, None)
            self.expiry.pop(key, None)

            return int(existed)

    def exists(self, key):
        with self.lock:
            self._cleanup(key)
            return int(key in self.data)

    def keys(self):
        with self.lock:
            for key in list(self.data):
                self._cleanup(key)

            return sorted(self.data.keys())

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

    def ttl(self, key):
        with self.lock:
            self._cleanup(key)

            if key not in self.data:
                return -2

            if key not in self.expiry:
                return -1

            return max(0, int(self.expiry[key] - time.time()))

    def persist(self, key):
        with self.lock:
            self._cleanup(key)

            if key not in self.data or key not in self.expiry:
                return 0

            self.expiry.pop(key)
            return 1

    def save(self, filename="miniredis_data.json"):
        with self.lock:
            for key in list(self.data):
                self._cleanup(key)

            payload = {
                "data": self.data,
                "expiry": self.expiry
            }

            temp_file = filename + ".tmp"

            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(payload, file, indent=4)

            os.replace(temp_file, filename)

        return "OK"

    def load(self, filename="miniredis_data.json"):
        if not os.path.exists(filename):
            return False

        with open(filename, "r", encoding="utf-8") as file:
            payload = json.load(file)

        with self.lock:
            self.data = payload.get("data", {})
            self.expiry = payload.get("expiry", {})

            for key in list(self.data):
                self._cleanup(key)

        return True
