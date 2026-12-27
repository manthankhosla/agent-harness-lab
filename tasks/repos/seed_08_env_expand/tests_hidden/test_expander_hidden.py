from src.expander import expand_env


def test_plain_var_and_populated_var():
    assert expand_env("host=${HOST:-localhost}:${PORT}", {"HOST": "db", "PORT": "5432"}) == "host=db:5432"
    assert expand_env("x=${MISSING}", {}) == "x="
