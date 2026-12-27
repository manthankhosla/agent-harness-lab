from src.expander import expand_env


def test_empty_env_uses_colon_dash_default():
    assert expand_env("port=${PORT:-8080}", {"PORT": ""}) == "port=8080"
    assert expand_env("port=${PORT:-8080}", {}) == "port=8080"
