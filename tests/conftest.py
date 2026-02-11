import pytest_asyncio
from app.db import Database
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
import pytest


@pytest_asyncio.fixture(loop_scope="function")
async def get_db():
    test_db_path = Path(__file__).parent.parent / "test.db"
    database = Database(test_db_path)

    await database.setup_db()

    yield database

    if test_db_path.exists():
        test_db_path.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def client(get_db):
    with TestClient(app) as c:
        c.app.state.db = get_db
        yield c
