from src.transform import preview_flip_horizontal


def test_empty_and_mutating_output_does_not_affect_orig():
    assert preview_flip_horizontal([]) == []
    orig = [[5, 6, 7]]
    out = preview_flip_horizontal(orig)
    out[0][0] = 99
    assert orig == [[5, 6, 7]]
