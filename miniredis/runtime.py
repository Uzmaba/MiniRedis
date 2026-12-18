
from miniredis.storage import Storage
from miniredis.commands import CommandProcessor


storage = Storage()
storage.load()

processor = CommandProcessor(storage)
