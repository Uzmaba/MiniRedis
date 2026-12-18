
from concurrent.futures import ThreadPoolExecutor

import pytest

from miniredis.storage import Storage


@pytest.fixture
def storage():
    return Storage()


def test_concurrent_increments(storage):
    storage.set("counter", 0)

    def increment():
        storage.incr("counter")

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(increment)
            for _ in range(1000)
        ]

        for future in futures:
            future.result()

    assert storage.get("counter") == "1000"


def test_concurrent_key_creation(storage):
    def create_key(number):
        storage.set(f"key_{number}", number)

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(create_key, number)
            for number in range(100)
        ]

        for future in futures:
            future.result()

    assert storage.dbsize() == 100


def test_msetnx_does_not_overwrite_existing_key(storage):
    storage.set("username", "existing")

    result = storage.msetnx([
        ("username", "new"),
        ("language", "Python")
    ])

    assert result == 0
    assert storage.get("username") == "existing"
    assert storage.exists("language") == 0


def test_concurrent_msetnx(storage):
    def create_user(value):
        return storage.msetnx([
            ("shared_user", value)
        ])

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(create_user, f"user_{number}")
            for number in range(10)
        ]

        results = [future.result() for future in futures]

    assert sum(results) == 1
    assert storage.exists("shared_user") == 1
