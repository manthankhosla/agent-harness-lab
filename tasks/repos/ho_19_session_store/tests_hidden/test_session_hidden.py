from src.session import SessionManager


def test_grant_dedup_and_lookup():
    mgr = SessionManager()
    s1 = mgr.create("alice")
    s1.grant("read")
    s1.grant("read")
    assert s1.scopes == ["read"]
    assert mgr.get(s1.token) is s1
