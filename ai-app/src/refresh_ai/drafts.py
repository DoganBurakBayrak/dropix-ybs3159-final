"""Onay bekleyen taslaklar (sipariş, kampanya): yalnızca bellekte, onu oluşturan tarayıcı oturumuna bağlı."""
import secrets
import threading
import time


class DraftStore:
    def __init__(self, ttl=30 * 60, max_items=200):
        self.ttl, self.max_items = ttl, max_items
        self._items = {}            # kimlik → (bitiş zamanı, sahip oturum, veri)
        self._lock = threading.Lock()

    def put(self, data, owner):
        """Taslağı saklar, tahmin edilemez (128 bit) bir kimlik döndürür."""
        now = time.time()
        with self._lock:
            for k in [k for k, item in self._items.items() if item[0] < now]:
                del self._items[k]
            while len(self._items) >= self.max_items:
                self._items.pop(next(iter(self._items)))
            pid = secrets.token_urlsafe(16)
            self._items[pid] = (now + self.ttl, owner, data)
        return pid

    def get(self, pid, owner, take=False):
        """Taslak yalnızca sahibine döner. Yoksa, süresi dolduysa ya da başka oturumsa None
        (üç durum dışarıdan ayırt edilemez). take=True ise yalnızca sahibi için tüketilir."""
        if not isinstance(pid, str) or not isinstance(owner, str) or not owner:
            return None
        with self._lock:
            item = self._items.get(pid)
            if not item or not secrets.compare_digest(item[1], owner):
                return None
            if take:
                del self._items[pid]
        return item[2] if item[0] >= time.time() else None
