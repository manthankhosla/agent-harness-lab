from src.ring import RingBuffer


def test_overwrite_and_capacity_one():
    rb = RingBuffer(2)
    for x in [1, 2, 3, 4]:
        rb.push(x)
    assert rb.items() == [3, 4]

    one = RingBuffer(1)
    one.push(10)
    assert one.items() == [10]
    one.push(20)
    assert one.items() == [20]
