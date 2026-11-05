"""
Shared test setup.

api.database reads SQLITE_DB_PATH the first time it is imported, so it is set
here, before any test module touches the API. That keeps the tests away from
the real scrpqa.db.
"""
import os
import tempfile

import pytest

_tmp_dir = tempfile.mkdtemp(prefix="scrpqa_tests_")
os.environ["SQLITE_DB_PATH"] = os.path.join(_tmp_dir, "test.db")


def pytest_addoption(parser):
    parser.addoption(
        "--update-baseline",
        action="store_true",
        default=False,
        help="Save the scores from this live run as the new regression baseline.",
    )


@pytest.fixture(scope="session")
def client():
    """FastAPI test client. Using it as a context manager runs the startup hook (creates tables)."""
    from fastapi.testclient import TestClient
    from api.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def fresh_db(client):
    """Empty the query log and notes tables so tests don't see each other's rows."""
    from api.database import SessionLocal, QueryLog
    from api.routes.notes import UserNote

    db = SessionLocal()
    try:
        db.query(QueryLog).delete()
        db.query(UserNote).delete()
        db.commit()
    finally:
        db.close()
