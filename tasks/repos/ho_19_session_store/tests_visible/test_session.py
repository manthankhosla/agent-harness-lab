from src.session import SessionManager


def test_session_scopes_do_not_leak():
    mgr = SessionManager()
    admin = mgr.create("u1")
    admin.grant("admin")
    guest = mgr.create("u2")
    assert guest.scopes == []
