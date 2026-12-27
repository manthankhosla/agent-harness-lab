from src.cache import LRUCache


def test_recency_and_eviction_count():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1  # b is now LRU
    cache.put("c", 3)  # evicts b
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    assert cache.stats() == {"hits": 3, "misses": 1, "evictions": 1}


def test_capacity_one():
    cache = LRUCache(1)
    cache.put("x", 1)
    cache.put("x", 2)
    assert cache.get("x") == 2
    assert cache.stats()["evictions"] == 0
