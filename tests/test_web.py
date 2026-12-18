
import unittest

from web import app, storage


class TestMiniRedisAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

        for key in storage.keys():
            storage.delete(key)

    def test_dashboard_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_server_status(self):
        response = self.client.get("/api/status")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "Online")

    def test_create_and_get_key(self):
        response = self.client.post(
            "/api/keys",
            json={"key": "test", "value": "Python"}
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/api/keys")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["key"], "test")

    def test_delete_key(self):
        storage.set("delete_test", "value")

        response = self.client.delete("/api/keys/delete_test")

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(storage.get("delete_test"))

    def test_expiration(self):
        storage.set("expiry_test", "value")

        response = self.client.post(
            "/api/keys/expiry_test/expire",
            json={"seconds": 60}
        )

        self.assertEqual(response.status_code, 200)
        self.assertGreater(storage.ttl("expiry_test"), 0)

    def test_persist_key(self):
        storage.set("persist_test", "value", ex=60)

        response = self.client.post(
            "/api/keys/persist_test/persist"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(storage.ttl("persist_test"), -1)

    def test_invalid_key(self):
        response = self.client.post(
            "/api/keys",
            json={"key": "", "value": "Python"}
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
