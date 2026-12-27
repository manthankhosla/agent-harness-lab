from src.cache import LRUCache


def test_update_existing_key_at_capacity_does_not_evict():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert cache.get("a") == 10
    assert cache.get("b") == 2
    assert cache.stats()["evictions"] == 0
