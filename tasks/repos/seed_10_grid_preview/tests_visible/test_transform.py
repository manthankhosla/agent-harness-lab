from src.transform import preview_flip_horizontal


def test_preview_does_not_mutate_input():
    orig = [[1, 2], [3, 4]]
    flipped = preview_flip_horizontal(orig)
    assert flipped == [[2, 1], [4, 3]]
    assert orig == [[1, 2], [3, 4]]
