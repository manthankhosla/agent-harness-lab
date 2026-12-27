from src.slugger import unique_slug


def test_first_collision_starts_at_two():
    assert unique_slug("post", {"post"}) == "post-2"
    assert unique_slug("post", {"post", "post-2"}) == "post-3"
