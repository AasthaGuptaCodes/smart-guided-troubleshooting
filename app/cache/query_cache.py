from collections import OrderedDict
from threading import Lock


class QueryCache:
    """Keep recent results by normalized query text."""

    def __init__(self, max_entries=256):
        self.max_entries = max_entries
        self._entries = OrderedDict()
        self._lock = Lock()

    @staticmethod
    def _key(query):
        return " ".join(query.split()).casefold()

    def get(self, query):
        key = self._key(query)
        with self._lock:
            if key not in self._entries:
                return None
            self._entries.move_to_end(key)
            return self._entries[key]

    def set(self, query, result):
        key = self._key(query)
        with self._lock:
            self._entries[key] = result
            self._entries.move_to_end(key)
            if len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)

    def clear(self):
        with self._lock:
            self._entries.clear()

    def size(self):
        with self._lock:
            return len(self._entries)
