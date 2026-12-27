from src.codec import compress_pair, decompress_pair


def test_roundtrip_strict():
    for pair in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        code = compress_pair(*pair)
        assert code in (0, 1)
        assert decompress_pair(code) == pair
