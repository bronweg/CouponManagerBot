import json

import pytest

from scripts.sqlite_db_init import initialize_db

TABLE_NAME = "coupons"


@pytest.fixture
def sqlite_config(tmp_path):
    """Config for a SQLite repository backed by an initialized temporary database."""
    db_path = str(tmp_path / "coupons.db")
    initialize_db(db_path, TABLE_NAME)
    return {"db_path": db_path, "table_name": TABLE_NAME}


@pytest.fixture
def sqlite_env(monkeypatch, sqlite_config):
    """Point the application at the temporary SQLite database."""
    monkeypatch.setattr("telegram_bot.dispatcher.COUPON_REPO_TYPE", "sqlite")
    monkeypatch.setattr("telegram_bot.dispatcher.COUPON_REPO_CONFIG", sqlite_config)
    monkeypatch.setenv("COUPON_REPO_CONFIG", json.dumps(sqlite_config))
    return sqlite_config
