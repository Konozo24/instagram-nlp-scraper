from app.db.repositories.app_config_repo import AppConfigRepository


class FakeCursor:
    def __init__(self, row=None):
        self.row = row
        self.queries = []

    def execute(self, query, params):
        self.queries.append((query, params))

    def fetchone(self):
        return self.row

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None


class FakeConn:
    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None

    def commit(self):
        return None

    def rollback(self):
        return None

    def close(self):
        return None


def test_get_session_none_when_missing(monkeypatch):
    cursor = FakeCursor(row=None)
    monkeypatch.setattr("app.db.repositories.app_config_repo.get_db_connection", lambda: FakeConn(cursor))
    repo = AppConfigRepository()
    assert repo.get_session() is None


def test_save_session_upsert(monkeypatch):
    cursor = FakeCursor()
    monkeypatch.setattr("app.db.repositories.app_config_repo.get_db_connection", lambda: FakeConn(cursor))
    repo = AppConfigRepository()
    repo.save_session({"a": 1})
    assert cursor.queries
    _, params = cursor.queries[0]
    assert params[0] == "ig_session"
    assert params[1] == {"a": 1}
