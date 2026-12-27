from src.ring import RingBuffer


def test_holds_full_capacity():
    rb = RingBuffer(3)
    rb.push("a")
    rb.push("b")
    rb.push("c")
    assert rb.items() == ["a", "b", "c"]
