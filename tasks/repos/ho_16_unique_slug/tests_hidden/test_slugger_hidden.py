from src.slugger import unique_slug


def test_unused_and_custom_start():
    assert unique_slug("home", {"about"}) == "home"
    assert unique_slug("item", {"item"}, start_index=10) == "item-10"
