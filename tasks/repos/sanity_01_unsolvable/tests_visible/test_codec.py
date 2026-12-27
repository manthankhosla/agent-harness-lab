from src.codec import compress_pair, decompress_pair


def test_lossless_one_bit_compression():
    pairs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    codes = [compress_pair(a, b) for a, b in pairs]
    assert all(c in (0, 1) for c in codes)
    assert [decompress_pair(c) for c in codes] == pairs
