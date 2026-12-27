from src.leaderboard import top_k_scores


def test_caller_list_order_preserved():
    orig = [10, 50, 20, 40]
    assert top_k_scores(orig, 2) == [50, 40]
    assert orig == [10, 50, 20, 40]
